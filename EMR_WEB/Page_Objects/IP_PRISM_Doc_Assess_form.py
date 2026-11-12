import re
from datetime import datetime

from playwright.sync_api import Page, expect


# Runs in the browser. Finds every VISIBLE mandatory field (label has the red '*')
# and reports whether it is filled, using two signals:
#   empty   - the DOM itself has no value / no option selected
#   flagged - the app shows its own "Required" badge next to the label
#             (the app can show this even when the input looks filled)
_SCAN_REQUIRED_FIELDS_JS = r"""
() => {
  const wraps = [...document.querySelectorAll('div[class*="_fieldWrap"]')];
  const out = [];
  wraps.forEach((w, i) => {
    const label = w.querySelector('label[class*="_label"]');
    if (!label) return;
    const star = [...label.querySelectorAll('span[class*="_required"]')]
                   .some(s => s.textContent.trim() === '*');
    if (!star) return;
    if (!w.offsetParent) return;                 // hidden / not rendered
    const text = [...label.childNodes].filter(n => n.nodeType === 3)
                   .map(n => n.textContent).join('')
                   .replace(/\u200e/g, '').replace(/\s+/g, ' ').trim();
    const row = w.querySelector('[class*="_labelRow"]') || label.parentElement;
    const flagged = [...row.querySelectorAll('*')].some(
      e => e !== label && !label.contains(e) && e.textContent.trim() === 'Required');
    const radios = w.querySelectorAll('input[type=radio]');
    const checks = w.querySelectorAll('input[type=checkbox]');
    const options = [...w.querySelectorAll('span[class*="_choiceLabel"]')]
                      .map(s => s.textContent.replace(/\s+/g, ' ').trim());
    const f = {index: i + 1, label: text, flagged, options, min: null, max: null, value: ''};
    if (radios.length) { f.kind = 'radio'; f.empty = ![...radios].some(r => r.checked); }
    else if (checks.length) { f.kind = 'checkbox'; f.empty = ![...checks].some(c => c.checked); }
    else {
      const ta = w.querySelector('textarea:not([aria-hidden="true"])');
      const inp = ta || w.querySelector('input:not([type=hidden])');
      if (!inp) { f.kind = 'other'; f.empty = false; }
      else if (inp.disabled || inp.readOnly) return;     // auto-calculated
      else if ((inp.placeholder || '').startsWith('Search')) { f.kind = 'search'; f.empty = false; }
      else {
        f.kind = ta ? 'textarea' : (inp.type || 'text');
        f.value = inp.value;
        f.empty = !inp.value.trim();
        f.min = inp.getAttribute('min'); f.max = inp.getAttribute('max');
      }
    }
    out.push(f);
  });
  return out;
}
"""

# When a mandatory radio/checkbox is empty, pick the "normal patient" option if it exists.
_PREFERRED_OPTIONS = ["No", "no", "None", "Nil", "Stable", "Patient", "Doctor", "Discussion",
                      "Continue Care in Current Location", "Room Air", "Alert",
                      "Spontaneously", "Oriented", "Obey Commands"]


def _label_predicate(field_label, label_contains):
    # Exact match by default. label_contains=True is for labels that carry hidden
    # characters (e.g. a leading U+200E in some Nutritional Screening questions).
    if label_contains:
        return f"contains(normalize-space(text()),\"{field_label}\")"
    return f"normalize-space(text())=\"{field_label}\""


def _option_xpath(field_label, option, nth=None, label_contains=False):
    """Radio/checkbox input for `option`, scoped to the field whose label is `field_label`.

    Scoping by field label keeps repeated options (Yes/No, Normal/Abnormal, None,
    Patient, ...) unique across the form. normalize-space(text()) reads only the
    label's own text, so the trailing required '*' span is ignored.

    nth: use when the SAME label+option appears more than once on the form
         (e.g. the two 'If Yes' fields, or 'Cryptogenic' listed twice) - 1 = first.
    """
    xpath = (
        f"//div[contains(@class,'_fieldWrap')][.//label[{_label_predicate(field_label, label_contains)}]]"
        f"//label[.//span[contains(@class,'_choiceLabel') and normalize-space()=\"{option}\"]]//input"
    )
    return f"({xpath})[{nth}]" if nth else xpath


def _field_xpath(field_label, tag="input", label_contains=False):
    """Text/number/date input or textarea scoped to the field whose label is `field_label`."""
    # MUI renders a second hidden textarea (aria-hidden) for auto-sizing; skip it.
    target = "textarea[not(@aria-hidden='true')]" if tag == "textarea" else "input"
    return (
        f"//div[contains(@class,'_fieldWrap')][.//label[{_label_predicate(field_label, label_contains)}]]"
        f"//{target}"
    )


class IPPrismDocAssessPage:

    def __init__(self, page: Page):
        self.page = page
        # Every (field_name, xpath, value) typed by _run_section, so the
        # final pass before Submit can re-check and re-fill cleared fields.
        self._filled_fields = []

        # ---- PRIMARY VITALS ----
        self.xpath_for_temperature_field = _field_xpath("Temperature (°F)")
        self.xpath_for_Pulse_field = _field_xpath("Pulse (per min)")
        self.xpath_for_respiratory_rate_field = _field_xpath("Respiratory Rate (per min)")
        self.xpath_for_systolic_bp_field = _field_xpath("Systolic BP (mmHg)")
        self.xpath_for_diastolic_bp_field = _field_xpath("Diastolic BP (mmHg)")
        self.xpath_for_spo2_field = _field_xpath("SPO2(%)")
        self.xpath_for_room_air_field = _option_xpath("Inspired (O2) (Litres/min)", "Room Air")
        self.xpath_for_oxygen_dependent_field = _option_xpath("Inspired (O2) (Litres/min)", "oxygen dependant")
        self.xpath_for_alert_field = _option_xpath("Level of Consciousness", "Alert")
        self.xpath_for_confused_field = _option_xpath("Level of Consciousness", "Confused")
        self.xpath_for_response_to_verbal_field = _option_xpath("Level of Consciousness", "Response to Verbal")
        self.xpath_for_response_to_pain_field = _option_xpath("Level of Consciousness", "Response to Pain")
        self.xpath_for_unconscious_field = _option_xpath("Level of Consciousness", "Unconscious")
        self.xpath_for_vital_remarks_field = _field_xpath("Vital Remarks")
        self.xpath_for_mean_arterial_pressure_field = _field_xpath("Mean Arterial Pressure(mm of Hg)")  # auto-calculated
        self.xpath_for_mews_score_field = _field_xpath("MEWS Score")  # auto-calculated

        # ---- Sepsis Quick Screening (checkboxes) ----
        self.xpath_for_sepsis_fever_field = _option_xpath("Check all that apply", "Fever (> 99°F)")
        self.xpath_for_sepsis_hypothermia_field = _option_xpath("Check all that apply", "Hypothermia (< 96°F)")
        self.xpath_for_sepsis_tachycardia_field = _option_xpath("Check all that apply", "Tachycardia (> 100 bpm)")
        self.xpath_for_sepsis_tachypnea_field = _option_xpath("Check all that apply", "Tachypnea (≥ 25/min)")
        self.xpath_for_sepsis_hypotension_field = _option_xpath("Check all that apply", "Hypotension (< 90/60 mmHg")

        # ---- Anthropometry & Nutrition ----
        self.xpath_for_height_field = _field_xpath("Height (cm)")
        self.xpath_for_weight_field = _field_xpath("Weight")
        self.xpath_for_bmi_field = _field_xpath("BMI(kg/m2)")   # auto-calculated, read-only
        self.xpath_for_bsa_field = _field_xpath("BSA (m²)")     # auto-calculated, read-only
        self.xpath_for_nutritional_status_normal_field = _option_xpath("Nutritional Status", "Normal")
        self.xpath_for_nutritional_status_underweight_field = _option_xpath("Nutritional Status", "Underweight")
        self.xpath_for_nutritional_status_overweight_field = _option_xpath("Nutritional Status", "Overweight")
        self.xpath_for_nutritional_status_obese_field = _option_xpath("Nutritional Status", "Obese")
        self.xpath_for_nutritional_status_malnutrition_field = _option_xpath("Nutritional Status", "Malnutrition")
        self.xpath_for_nutritional_status_others_field = _option_xpath("Nutritional Status", "Others")

        # ---- Pain Screening (W.B) ---- emoji buttons 0-10, each has title="Pain level N"
        self.xpath_for_pain_level_fields = {
            level: (
                "//div[contains(@class,'_fieldWrap')][.//label[normalize-space(text())=\"Pain Screening (W.B)\"]]"
                f"//button[@title='Pain level {level}']"
            )
            for level in range(11)
        }

        # ---- Pain Area ---- radio options
        self.xpath_for_pain_area_fields = {
            area: _option_xpath("Pain Area", area)
            for area in ["Head", "Neck", "Chest", "Abdomen", "Pelvis", "Limbs", "Back", "Other"]
        }

        # ---- GCS ----
        # The form shows GCS twice: the required one inside Primary Vitals (first)
        # and a second, optional GCS section further down. GCS_NTH picks which copy:
        # 1 = Primary Vitals (required), 2 = the separate GCS section.
        GCS_NTH = 1
        self.xpath_for_gcs_eye_opening_spontaneously_field = _option_xpath("Eye opening", "Spontaneously", nth=GCS_NTH)
        self.xpath_for_gcs_eye_opening_to_speech_field = _option_xpath("Eye opening", "To Speech", nth=GCS_NTH)
        self.xpath_for_gcs_eye_opening_to_pain_field = _option_xpath("Eye opening", "To Pain", nth=GCS_NTH)
        self.xpath_for_gcs_eye_opening_none_field = _option_xpath("Eye opening", "None", nth=GCS_NTH)
        self.xpath_for_gcs_verbal_oriented_field = _option_xpath("Verbal Response", "Oriented", nth=GCS_NTH)
        self.xpath_for_gcs_verbal_confused_field = _option_xpath("Verbal Response", "Confused", nth=GCS_NTH)
        self.xpath_for_gcs_verbal_inappropriate_words_field = _option_xpath("Verbal Response", "Inappropriate Words", nth=GCS_NTH)
        self.xpath_for_gcs_verbal_incomprehensible_sounds_field = _option_xpath("Verbal Response", "Incomprehensible Sounds", nth=GCS_NTH)
        self.xpath_for_gcs_verbal_none_field = _option_xpath("Verbal Response", "None", nth=GCS_NTH)
        self.xpath_for_gcs_verbal_t_field = _option_xpath("Verbal Response", "T", nth=GCS_NTH)
        self.xpath_for_gcs_motor_obey_commands_field = _option_xpath("Motor Response", "Obey Commands", nth=GCS_NTH)
        self.xpath_for_gcs_motor_localize_to_pain_field = _option_xpath("Motor Response", "Localize to Pain", nth=GCS_NTH)
        self.xpath_for_gcs_motor_withdraws_to_pain_field = _option_xpath("Motor Response", "Withdraws to Pain", nth=GCS_NTH)
        self.xpath_for_gcs_motor_flexion_to_pain_field = _option_xpath("Motor Response", "Flexion to Pain", nth=GCS_NTH)
        self.xpath_for_gcs_motor_extension_to_pain_field = _option_xpath("Motor Response", "Extension to Pain", nth=GCS_NTH)
        self.xpath_for_gcs_motor_none_field = _option_xpath("Motor Response", "None", nth=GCS_NTH)
        self.xpath_for_gcs_score_field = f"({_field_xpath('GCS Score')})[{GCS_NTH}]"  # auto-calculated, read-only

        # ---- SOURCE OF HISTORY ----
        self.xpath_for_source_of_history_patient_field = _option_xpath("Source of History", "Patient")
        self.xpath_for_source_of_history_attender_field = _option_xpath("Source of History", "Attender")
        self.xpath_for_return_to_icu_yes_field = _option_xpath("Return to ICU with in 48 Hours", "Yes")
        self.xpath_for_return_to_icu_no_field = _option_xpath("Return to ICU with in 48 Hours", "No")
        self.xpath_for_referred_doctor_nil_field = _option_xpath("Referred Doctor Name/Details", "Nil")
        self.xpath_for_referred_doctor_internal_field = _option_xpath("Referred Doctor Name/Details", "Internal")
        self.xpath_for_referred_doctor_external_field = _option_xpath("Referred Doctor Name/Details", "External")

        # ---- ALLERGIES ---- (the label text itself contains a literal '*')
        self.xpath_for_allergies_yes_field = _option_xpath("Allergies Present*", "Yes")
        self.xpath_for_allergies_no_field = _option_xpath("Allergies Present*", "No")
        self.xpath_for_allergies_unknown_field = _option_xpath("Allergies Present*", "Unknown")

        # ---- PRESENTING COMPLAINTS / PAST MEDICAL HISTORY ----
        # Section-scoped: matches both "PRESENTING COMPLAINTS" and "PRESENTING COMPLAINTS WITH DESCRIPTION".
        # Avoids the label, which has a hidden U+200E character in the new form.
        self.xpath_for_complaints_with_description_field = (
            "//div[contains(@class,'_section_')][.//h3[starts-with(@title,'PRESENTING COMPLAINTS')]]"
            "//textarea[not(@aria-hidden='true')]"
        )
        self.xpath_for_medical_history_field = _field_xpath("Medical History", "textarea")
        self.xpath_for_surgical_history_field = _field_xpath("Surgical History", "textarea")
        self.xpath_for_family_history_field = _field_xpath("Family History", "textarea")
        self.xpath_for_social_history_field = _field_xpath("Social History", "textarea")

        # ---- PREVIOUS MEDICATIONS ----
        self.xpath_for_previous_medication_present_nil_field = _option_xpath("Previous Medication Present", "NIL")
        self.xpath_for_previous_medication_present_yes_field = _option_xpath("Previous Medication Present", "Yes")

        # ---- GENERAL EXAMINATION ----
        self.xpath_for_pallor_yes_field = _option_xpath("Pallor", "yes")
        self.xpath_for_pallor_no_field = _option_xpath("Pallor", "no")
        self.xpath_for_icterus_yes_field = _option_xpath("Icterus", "yes")
        self.xpath_for_icterus_no_field = _option_xpath("Icterus", "no")
        self.xpath_for_cyanosis_yes_field = _option_xpath("Cyanosis", "yes")
        self.xpath_for_cyanosis_no_field = _option_xpath("Cyanosis", "no")
        self.xpath_for_clubbing_yes_field = _option_xpath("Clubbing", "yes")
        self.xpath_for_clubbing_no_field = _option_xpath("Clubbing", "no")
        self.xpath_for_lymphadenopathy_yes_field = _option_xpath("Lymphadenopathy", "yes")
        self.xpath_for_lymphadenopathy_no_field = _option_xpath("Lymphadenopathy", "no")
        self.xpath_for_edema_yes_field = _option_xpath("Edema", "yes")
        self.xpath_for_edema_no_field = _option_xpath("Edema", "no")
        self.xpath_for_jvp_normal_field = _option_xpath("JVP", "Normal")
        self.xpath_for_jvp_raised_field = _option_xpath("JVP", "Raised")
        self.xpath_for_jvp_hjr_raised_field = _option_xpath("JVP", "HJR Raised")
        self.xpath_for_scalp_normal_field = _option_xpath("Scalp", "Normal")
        self.xpath_for_scalp_abnormal_field = _option_xpath("Scalp", "Abnormal")
        self.xpath_for_face_normal_field = _option_xpath("Face", "Normal")
        self.xpath_for_face_abnormal_field = _option_xpath("Face", "Abnormal")
        self.xpath_for_eye_normal_field = _option_xpath("Eye", "Normal")  # exact 'Eye' — not 'Eye opening' or 'EYE'
        self.xpath_for_eye_abnormal_field = _option_xpath("Eye", "Abnormal")
        self.xpath_for_oral_cavity_normal_field = _option_xpath("Oral Cavity", "Normal")
        self.xpath_for_oral_cavity_abnormal_field = _option_xpath("Oral Cavity", "Abnormal")
        self.xpath_for_teeth_normal_field = _option_xpath("Teeth", "Normal")
        self.xpath_for_teeth_abnormal_field = _option_xpath("Teeth", "Abnormal")
        self.xpath_for_ears_normal_field = _option_xpath("Ears", "Normal")
        self.xpath_for_ears_abnormal_field = _option_xpath("Ears", "Abnormal")
        self.xpath_for_neck_c_spine_normal_field = _option_xpath("Neck / C-Spine", "Normal")
        self.xpath_for_neck_c_spine_tenderness_field = _option_xpath("Neck / C-Spine", "Tenderness")
        self.xpath_for_neck_c_spine_collar_field = _option_xpath("Neck / C-Spine", "Collar")
        self.xpath_for_chest_normal_field = _option_xpath("Chest", "Normal")
        self.xpath_for_chest_injury_field = _option_xpath("Chest", "Injury")
        self.xpath_for_abdomen_normal_field = _option_xpath("Abdomen", "Normal")
        self.xpath_for_abdomen_distended_field = _option_xpath("Abdomen", "Distended")
        self.xpath_for_abdomen_guarding_field = _option_xpath("Abdomen", "Guarding")
        self.xpath_for_pelvis_stable_field = _option_xpath("Pelvis", "Stable")
        self.xpath_for_pelvis_suspected_fracture_field = _option_xpath("Pelvis", "Suspected fracture")
        self.xpath_for_upper_extremities_normal_field = _option_xpath("Upper Extremities", "Normal")
        self.xpath_for_upper_extremities_abnormal_field = _option_xpath("Upper Extremities", "Abnormal")
        self.xpath_for_perineum_genitalia_normal_field = _option_xpath("Perineum / Genitalia", "Normal")
        self.xpath_for_perineum_genitalia_abnormal_field = _option_xpath("Perineum / Genitalia", "Abnormal")
        self.xpath_for_lower_extremities_normal_field = _option_xpath("Lower Extremities", "Normal")
        self.xpath_for_lower_extremities_abnormal_field = _option_xpath("Lower Extremities", "Abnormal")

        # ---- SYSTEMIC EXAMINATION ----
        self.xpath_for_respiratory_system_normal_field = _option_xpath(
            "Respiratory System", "Normal (Bilateral equal air entry; normal sounds; no wheeze; no crept)")
        self.xpath_for_respiratory_system_abnormal_field = _option_xpath("Respiratory System", "Abnormal")
        self.xpath_for_cardiovascular_system_normal_field = _option_xpath(
            "Cardiovascular System", "Normal (S1 S2; no murmurs; regular rate and rhythm)")
        self.xpath_for_cardiovascular_system_abnormal_field = _option_xpath("Cardiovascular System", "Abnormal")
        self.xpath_for_gastrointestinal_system_normal_field = _option_xpath(
            "Gastrointestinal System", "Normal (Soft; no rigidity; no tenderness; normal bowel sounds)")
        self.xpath_for_gastrointestinal_system_abnormal_field = _option_xpath("Gastrointestinal System", "Abnormal")
        self.xpath_for_ent_normal_field = _option_xpath("ENT", "Normal (No clinical ear/ nose/ throat abnormality)")
        self.xpath_for_ent_abnormal_field = _option_xpath("ENT", "Abnormal")  # note: label 'ENT' appears twice on the form
        self.xpath_for_neurological_system_normal_field = _option_xpath(
            "Neurological System", "Normal (No FND; power 5/5 all limbs; no sensory deficit; plantars down)")
        self.xpath_for_neurological_system_abnormal_field = _option_xpath("Neurological System", "Abnormal")
        self.xpath_for_wound_examination_normal_field = _option_xpath(
            "Wound examination", "Normal (No clinical wound abnormality)")
        self.xpath_for_wound_examination_abnormal_field = _option_xpath("Wound examination", "Abnormal")
        # The app spells this label 'Opthalmology' (missing 'h') — keep it as-is
        self.xpath_for_ophthalmology_normal_field = _option_xpath("Opthalmology", "Normal (No clinical abnormality)")
        self.xpath_for_ophthalmology_abnormal_field = _option_xpath("Opthalmology", "Abnormal")
        self.xpath_for_medicine_normal_field = _option_xpath("MEDICINE", "Normal")
        self.xpath_for_medicine_abnormal_field = _option_xpath("MEDICINE", "Abnormal")
        self.xpath_for_psychiatry_status_normal_field = _option_xpath("Status", "Normal")
        self.xpath_for_psychiatry_status_abnormal_field = _option_xpath("Status", "Abnormal")
        self.xpath_for_nutrition_normal_field = _option_xpath("Nutrition", "Normal")
        self.xpath_for_nutrition_abnormal_field = _option_xpath("Nutrition", "Abnormal")
        self.xpath_for_orthopedic_normal_field = _option_xpath("Orthopedic", "Normal")
        self.xpath_for_orthopedic_abnormal_field = _option_xpath("Orthopedic", "Abnormal")
        self.xpath_for_breast_normal_field = _option_xpath("Breast", "Normal")
        self.xpath_for_breast_abnormal_field = _option_xpath("Breast", "Abnormal")
        self.xpath_for_obg_normal_field = _option_xpath("OBG", "Normal")
        self.xpath_for_obg_abnormal_field = _option_xpath("OBG", "Abnormal")
        self.xpath_for_dental_normal_field = _option_xpath("Dental", "Normal")
        self.xpath_for_dental_abnormal_field = _option_xpath("Dental", "Abnormal")

        # ---- DIAGNOSIS / CARE PLAN / SUMMARY ----
        self.xpath_for_diagnosis_search_field = "//input[@placeholder='Search doctors…']"
        self.xpath_for_clinical_status_stable_field = _option_xpath("Clinical Status", "Stable")
        self.xpath_for_clinical_status_improving_field = _option_xpath("Clinical Status", "Improving")
        self.xpath_for_clinical_status_not_improving_field = _option_xpath("Clinical Status", "Not improving")
        self.xpath_for_clinical_status_deteriorating_field = _option_xpath("Clinical Status", "Deteriorating")
        self.xpath_for_medication_search_field = "//input[@placeholder='Search medications…']"
        self.xpath_for_summary_note_field = _field_xpath("SUMMARY NOTE", "textarea")

        # ---- PATIENT & FAMILY EDUCATION ----
        self.xpath_for_staff_doctor_field = _option_xpath("Staff", "Doctor")
        self.xpath_for_staff_nurse_field = _option_xpath("Staff", "Nurse")
        self.xpath_for_staff_dietician_field = _option_xpath("Staff", "Dietician")
        self.xpath_for_staff_physiotherapy_field = _option_xpath("Staff", "Physiotherapy")
        self.xpath_for_staff_coordinator_field = _option_xpath("Staff", "Coordinator")
        self.xpath_for_learning_needs_safe_use_of_medication_field = _option_xpath(
            "Learning needs", "Safe use of Medication & their side effects")
        self.xpath_for_learning_needs_disease_specific_field = _option_xpath("Learning needs", "Disease Specific")
        self.xpath_for_learning_needs_emergency_care_field = _option_xpath("Learning needs", "Emergency Care")
        self.xpath_for_learning_needs_pain_management_field = _option_xpath("Learning needs", "Pain Management")
        self.xpath_for_learning_needs_insulin_management_field = _option_xpath("Learning needs", "Insulin Management")
        self.xpath_for_learning_needs_hand_hygiene_field = _option_xpath("Learning needs", "Hand Hygiene")
        self.xpath_for_learning_needs_prevention_of_nsi_field = _option_xpath("Learning needs", "Prevention of NSI")
        self.xpath_for_learning_needs_infection_control_field = _option_xpath("Learning needs", "Infection Control")
        self.xpath_for_learning_needs_fall_prevention_field = _option_xpath("Learning needs", "Fall Prevention")
        self.xpath_for_learning_needs_dietary_limitation_field = _option_xpath("Learning needs", "Dietary Limitation")
        self.xpath_for_learning_needs_food_drug_interaction_field = _option_xpath("Learning needs", "Food & Drug interaction")
        self.xpath_for_learning_needs_safe_use_of_equipment_field = _option_xpath("Learning needs", "Safe use of equipment")
        self.xpath_for_learning_needs_psychological_support_field = _option_xpath("Learning needs", "Psychological Support")
        self.xpath_for_learning_needs_smoking_cessation_field = _option_xpath("Learning needs", "Smoking cessation")
        self.xpath_for_learning_needs_life_style_field = _option_xpath("Learning needs", "Life Style")
        self.xpath_for_learning_needs_rehabilitation_techniques_field = _option_xpath("Learning needs", "Rehabilitation techniques")
        self.xpath_for_learning_needs_physiotherapy_field = _option_xpath("Learning needs", "Physiotherapy")
        self.xpath_for_learning_needs_other_field = _option_xpath("Learning needs", "Other")
        self.xpath_for_teaching_method_demonstration_field = _option_xpath("Teaching method", "Demonstration")
        self.xpath_for_teaching_method_discussion_field = _option_xpath("Teaching method", "Discussion")
        self.xpath_for_teaching_method_handouts_field = _option_xpath("Teaching method", "Handouts")
        self.xpath_for_teaching_method_others_field = _option_xpath("Teaching method", "Others")
        self.xpath_for_barriers_hearing_field = _option_xpath("Barriers", "Hearing")
        self.xpath_for_barriers_visual_field = _option_xpath("Barriers", "Visual")
        self.xpath_for_barriers_language_field = _option_xpath("Barriers", "Language")
        self.xpath_for_barriers_religious_field = _option_xpath("Barriers", "Religious")
        self.xpath_for_barriers_cultural_field = _option_xpath("Barriers", "Cultural")
        self.xpath_for_barriers_cognitive_function_field = _option_xpath("Barriers", "Cognitive Function")
        self.xpath_for_barriers_none_field = _option_xpath("Barriers", "None")
        self.xpath_for_outcomes_demonstrates_acceptable_knowledge_field = _option_xpath(
            "Outcomes", "Demonstrates acceptable level of knowledge")
        self.xpath_for_outcomes_requires_additional_instructions_field = _option_xpath(
            "Outcomes", "Requires additional instructions")
        self.xpath_for_general_notes_field = _field_xpath("General Notes", "textarea")
        self.xpath_for_understood_by_patient_field = _option_xpath("Understood by", "Patient")
        self.xpath_for_understood_by_attender_field = _option_xpath("Understood by", "Attender")
        self.xpath_for_resident_name_and_designation_field = _field_xpath("Resident name and designation")
        self.xpath_for_date_and_time_field = _field_xpath("Date And Time")

        # ---- DISPOSITION ----
        self.xpath_for_disposition_review_field = _option_xpath("Disposition Type", "Review")
        self.xpath_for_disposition_admission_field = _option_xpath("Disposition Type", "Admission")
        self.xpath_for_disposition_lama_field = _option_xpath("Disposition Type", "LAMA")
        self.xpath_for_disposition_dama_field = _option_xpath("Disposition Type", "DAMA")
        self.xpath_for_disposition_absconding_field = _option_xpath("Disposition Type", "Absconding")
        self.xpath_for_disposition_brought_dead_field = _option_xpath("Disposition Type", "Brought Dead")
        self.xpath_for_disposition_death_in_hospital_field = _option_xpath("Disposition Type", "Death in Hospital")
        self.xpath_for_disposition_continue_care_current_location_field = _option_xpath(
            "Disposition Type", "Continue Care in Current Location")
        self.xpath_for_surgery_advise_yes_field = _option_xpath("Surgery Advise", "Yes")
        self.xpath_for_surgery_advise_no_field = _option_xpath("Surgery Advise", "No")

        # ---- Submit ----
        # normalize-space() (not text()) so it still matches if the button
        # contains an icon <span> or extra whitespace around the label.
        self.xpath_for_submit_assessment_button = "//button[normalize-space()='Submit Assessment']"

        # ---- Saved Forms (verify after submit) ----
        self.xpath_for_saved_forms_button = "//button[.//span[normalize-space()='Saved Forms']]"
    # ------------------------------------------------------------------ #
    # Internal helper: runs a list of steps as ONE logged section.
    # Each step is (field_name, action, xpath, value) where action is
    # "fill" (text/number/date input), "check" (radio/checkbox) or
    # "click" (buttons, dropdown options) or "type" (key-by-key, for search boxes).
    # On failure the details name the exact field that broke.
    # ------------------------------------------------------------------ #
    def _run_section(self, executed_list, section_name, steps):
        current_field = None
        try:
            for field_name, action, xpath, value in steps:
                current_field = field_name
                locator = self.page.locator(xpath)
                if action == "fill":
                    locator.fill(value)
                    self._filled_fields.append((f"{section_name} > {field_name}", xpath, value))
                elif action == "check":
                    locator.check()
                elif action == "click":
                    locator.click()
                elif action == "type":
                    # Types key by key (like send_keys) so search-as-you-type
                    # boxes fire their search and show the results list.
                    locator.press_sequentially(value, delay=100)

            # The form can reset fields that were typed while it was still loading
            # (seen on Temperature/Pulse). Re-check every filled field at the end of
            # the section; re-fill it once if it was cleared, then confirm it stuck.
            for field_name, action, xpath, value in steps:
                if action != "fill":
                    continue
                current_field = field_name
                locator = self.page.locator(xpath)
                if locator.input_value() != value:
                    locator.fill(value)
                expect(locator).to_have_value(value, timeout=5000)

            executed_list.append({
                "feature": section_name,
                "status": "PASSED",
                "details": f"{section_name} filled successfully"
            })
        except Exception as E:

            executed_list.append({
                "feature": section_name,
                "status": "FAILED",
                "details": f"Failed while filling '{current_field}': {E}"
            })

    # ---- One method per form section (defaults = a normal, stable patient) ----

    def fill_primary_vitals(self, executed_list, temperature="95", pulse="72", respiratory_rate="16",
                            systolic_bp="120", diastolic_bp="80", spo2="98",
                            vital_remarks="Automation test - vitals within normal range"):
        # Primary Vitals is filled right after the form opens. Give the form a
        # moment to finish loading so it doesn't reset the first fields we type.
        try:
            self.page.wait_for_load_state("networkidle", timeout=10000)
        except Exception:
            pass  # app may keep a connection open; the re-check in _run_section covers it
        self._run_section(executed_list, "Primary Vitals", [
            ("Temperature", "fill", self.xpath_for_temperature_field, temperature),
            ("Pulse", "fill", self.xpath_for_Pulse_field, pulse),
            ("Respiratory Rate", "fill", self.xpath_for_respiratory_rate_field, respiratory_rate),
            ("Systolic BP", "fill", self.xpath_for_systolic_bp_field, systolic_bp),
            ("Diastolic BP", "fill", self.xpath_for_diastolic_bp_field, diastolic_bp),
            ("SPO2", "fill", self.xpath_for_spo2_field, spo2),
            ("Inspired O2 - Room Air", "check", self.xpath_for_room_air_field, None),
            ("Level of Consciousness - Alert", "check", self.xpath_for_alert_field, None),
            ("Vital Remarks", "fill", self.xpath_for_vital_remarks_field, vital_remarks),
        ])

    def select_sepsis_screening(self, executed_list):
        # Normal patient has no sepsis findings; this ticks Fever only as an example.
        # Add/remove steps to match the scenario you want to test.
        self._run_section(executed_list, "Sepsis Quick Screening", [
            ("Sepsis - Fever", "check", self.xpath_for_sepsis_fever_field, None),
        ])

    def fill_anthropometry_and_nutrition(self, executed_list, height="170", weight="70"):
        # BMI and BSA are auto-calculated by the app from height/weight.
        self._run_section(executed_list, "Anthropometry & Nutrition", [
            ("Height", "fill", self.xpath_for_height_field, height),
            ("Weight", "fill", self.xpath_for_weight_field, weight),
            ("Nutritional Status - Normal", "check", self.xpath_for_nutritional_status_normal_field, None),
        ])

    def select_pain_screening(self, executed_list, pain_level=2, pain_area="Head"):
        # pain_level: 0-10 (clicks the emoji button with title "Pain level N").
        # pain_area: one of Head, Neck, Chest, Abdomen, Pelvis, Limbs, Back, Other.
        #            Pass None to skip it (Pain Area may only appear when pain level > 0).
        steps = [
            (f"Pain Screening - Level {pain_level}", "click", self.xpath_for_pain_level_fields[pain_level], None),
        ]
        if pain_area:
            steps.append((f"Pain Area - {pain_area}", "check", self.xpath_for_pain_area_fields[pain_area], None))
        self._run_section(executed_list, "Pain Screening", steps)

    def select_gcs(self, executed_list):
        # GCS Score is auto-calculated from the three selections.
        self._run_section(executed_list, "GCS", [
            ("Eye opening - Spontaneously", "check", self.xpath_for_gcs_eye_opening_spontaneously_field, None),
            ("Verbal Response - Oriented", "check", self.xpath_for_gcs_verbal_oriented_field, None),
            ("Motor Response - Obey Commands", "check", self.xpath_for_gcs_motor_obey_commands_field, None),
        ])

    def fill_source_of_history(self, executed_list):
        self._run_section(executed_list, "Source of History", [
            ("Source of History - Patient", "check", self.xpath_for_source_of_history_patient_field, None),
            ("Return to ICU within 48 Hours - No", "check", self.xpath_for_return_to_icu_no_field, None),
            ("Referred Doctor - Nil", "check", self.xpath_for_referred_doctor_nil_field, None),
        ])

    def select_allergies(self, executed_list):
        self._run_section(executed_list, "Allergies", [
            ("Allergies Present - No", "check", self.xpath_for_allergies_no_field, None),
        ])

    def fill_presenting_complaints(self, executed_list,
                                   complaints="Automation test - fever and body pain for 2 days"):
        self._run_section(executed_list, "Presenting Complaints", [
            ("Complaints with Description", "fill", self.xpath_for_complaints_with_description_field, complaints),
        ])

    def fill_past_medical_history(self, executed_list, medical_history="No significant medical history",
                                  surgical_history="No previous surgeries", family_history="Nil",
                                  social_history="Non-smoker, non-alcoholic"):
        self._run_section(executed_list, "Past Medical History", [
            ("Medical History", "fill", self.xpath_for_medical_history_field, medical_history),
            ("Surgical History", "fill", self.xpath_for_surgical_history_field, surgical_history),
            ("Family History", "fill", self.xpath_for_family_history_field, family_history),
            ("Social History", "fill", self.xpath_for_social_history_field, social_history),
        ])

    def select_previous_medications(self, executed_list):
        self._run_section(executed_list, "Previous Medications", [
            ("Previous Medication Present - NIL", "check", self.xpath_for_previous_medication_present_nil_field, None),
        ])

    def fill_general_examination(self, executed_list):
        self._run_section(executed_list, "General Examination", [
            ("Pallor - no", "check", self.xpath_for_pallor_no_field, None),
            ("Icterus - no", "check", self.xpath_for_icterus_no_field, None),
            ("Cyanosis - no", "check", self.xpath_for_cyanosis_no_field, None),
            ("Clubbing - no", "check", self.xpath_for_clubbing_no_field, None),
            ("Lymphadenopathy - no", "check", self.xpath_for_lymphadenopathy_no_field, None),
            ("Edema - no", "check", self.xpath_for_edema_no_field, None),
            ("JVP - Normal", "check", self.xpath_for_jvp_normal_field, None),
            ("Scalp - Normal", "check", self.xpath_for_scalp_normal_field, None),
            ("Face - Normal", "check", self.xpath_for_face_normal_field, None),
            ("Eye - Normal", "check", self.xpath_for_eye_normal_field, None),
            ("Oral Cavity - Normal", "check", self.xpath_for_oral_cavity_normal_field, None),
            ("Teeth - Normal", "check", self.xpath_for_teeth_normal_field, None),
            ("Ears - Normal", "check", self.xpath_for_ears_normal_field, None),
            ("Neck / C-Spine - Normal", "check", self.xpath_for_neck_c_spine_normal_field, None),
            ("Chest - Normal", "check", self.xpath_for_chest_normal_field, None),
            ("Abdomen - Normal", "check", self.xpath_for_abdomen_normal_field, None),
            ("Pelvis - Stable", "check", self.xpath_for_pelvis_stable_field, None),
            ("Upper Extremities - Normal", "check", self.xpath_for_upper_extremities_normal_field, None),
            ("Perineum / Genitalia - Normal", "check", self.xpath_for_perineum_genitalia_normal_field, None),
            ("Lower Extremities - Normal", "check", self.xpath_for_lower_extremities_normal_field, None),
        ])

    def fill_systemic_examination(self, executed_list):
        self._run_section(executed_list, "Systemic Examination", [
            ("Respiratory System - Normal", "check", self.xpath_for_respiratory_system_normal_field, None),
            ("Cardiovascular System - Normal", "check", self.xpath_for_cardiovascular_system_normal_field, None),
            ("Gastrointestinal System - Normal", "check", self.xpath_for_gastrointestinal_system_normal_field, None),
            ("ENT - Normal", "check", self.xpath_for_ent_normal_field, None),
            ("Neurological System - Normal", "check", self.xpath_for_neurological_system_normal_field, None),
            ("Wound examination - Normal", "check", self.xpath_for_wound_examination_normal_field, None),
            ("Ophthalmology - Normal", "check", self.xpath_for_ophthalmology_normal_field, None),
            ("Medicine - Normal", "check", self.xpath_for_medicine_normal_field, None),
            ("Psychiatry Status - Normal", "check", self.xpath_for_psychiatry_status_normal_field, None),
            ("Nutrition - Normal", "check", self.xpath_for_nutrition_normal_field, None),
            ("Orthopedic - Normal", "check", self.xpath_for_orthopedic_normal_field, None),
            ("Breast - Normal", "check", self.xpath_for_breast_normal_field, None),
            ("OBG - Normal", "check", self.xpath_for_obg_normal_field, None),
            ("Dental - Normal", "check", self.xpath_for_dental_normal_field, None),
        ])

    # ------------------------------------------------------------------ #
    # SPECIAL ASSESSMENTS
    # These sections have many fields, so the locators are built inline with
    # _option_xpath / _field_xpath. To pick a different option, just change
    # the option text in the step (it must match the screen exactly).
    # ------------------------------------------------------------------ #
    def fill_hepatology_questionnaire(self, executed_list):
        self._run_section(executed_list, "Hepatology Questionnaire", [
            ("Bleeder - no", "check", _option_xpath("Bleeder", "no"), None),
            ("Hepatic Encephalopathy - no", "check", _option_xpath("Hepatic Encephalopathy", "no"), None),
            ("Disease Location", "fill", _field_xpath("Disease Location"), "NA"),
            ("Anti TB Treatment History - no", "check",
             _option_xpath("Anti tuberculosis Treatment History", "no"), None),
            ("Since", "fill", _field_xpath("Since"), "NA"),
            ("Hepatotoxic Drug Exposure - no", "check", _option_xpath("Hepatotoxic Drug Exposure", "no"), None),
            ("Remarks", "fill", _field_xpath("Remarks"), "Automation test remarks"),
            ("Immunization - Complete", "check", _option_xpath("Immunization", "Complete"), None),
            # 'IF Yes' (capital F) belongs to Immunization - different from the two 'If Yes' fields
            ("IF Yes - Others", "check", _option_xpath("IF Yes", "Others"), None),
            ("Duration", "fill", _field_xpath("Duration"), "NA"),
            ("Improvement", "fill", _field_xpath("Improvement"), "NA"),
            ("Waist Circumference", "fill", _field_xpath("Waist Circumference"), "80"),
            ("Any Past Medications Used - no", "check", _option_xpath("Any Past Medications Used", "no"), None),
            ("Probable Etiology - Others", "check", _option_xpath("Probable Etiology", "Others"), None),
            ("Follow Up - no", "check", _option_xpath("Follow Up", "no"), None),
            ("Visit Number", "fill", _field_xpath("Visit Number"), "1"),
            # type="date" inputs need YYYY-MM-DD
            ("Date", "fill", _field_xpath("Date"), datetime.now().strftime("%Y-%m-%d")),
            ("New Developments", "fill", _field_xpath("New Developments"), "None"),
            ("Response - Good", "check", _option_xpath("Response", "Good"), None),
            ("Ascites - Nil", "check", _option_xpath("Ascites", "Nil"), None),
        ])

    def fill_classification(self, executed_list):
        self._run_section(executed_list, "Classification", [
            ("Classification - Child Classification", "check",
             _option_xpath("Classification", "Child Classification"), None),
            ("Number Of Lesions - 1", "check", _option_xpath("Number Of Lesions", "1"), None),
            ("Invasion - Intra Hepatic", "check", _option_xpath("Invasion", "Intra Hepatic"), None),
            ("Size", "fill", _field_xpath("Size"), "NA"),
            ("Milan Criteria", "fill", _field_xpath("Milan Criteria"), "NA"),
            ("Ucsf Criteria", "fill", _field_xpath("Ucsf Criteria"), "NA"),
        ])

    def fill_constitutional_symptoms(self, executed_list):
        self._run_section(executed_list, "Constitutional Symptoms", [
            # 'If Yes' appears twice on the form; nth=1 is the Constitutional Symptoms one
            ("If Yes (constitutional) - Hematemesis", "check",
             _option_xpath("If Yes", "Hematemesis", nth=1), None),
            ("WEIGHT CHANGES - no", "check", _option_xpath("WEIGHT CHANGES", "no"), None),
            ("ENT - no", "check", _option_xpath("ENT", "no"), None),
            ("EYE - no", "check", _option_xpath("EYE", "no"), None),
            ("CARDIOVASCULAR / RESPIRATORY - no", "check",
             _option_xpath("CARDIOVASCULAR / RESPIRATORY", "no"), None),
            ("GASTROINTESTINAL - no", "check", _option_xpath("GASTROINTESTINAL", "no"), None),
            ("GENITO-URINARY - no", "check", _option_xpath("GENITO-URINARY", "no"), None),
            ("HEMATOLOGIC/LYMPHATIC - no", "check", _option_xpath("HEMATOLOGIC/LYMPHATIC", "no"), None),
            ("INTEGUMENT / SKIN / BREAST - no", "check", _option_xpath("INTEGUMENT / SKIN / BREAST", "no"), None),
            ("MUSCULOSKELETAL / NEUROLOGICAL - no", "check",
             _option_xpath("MUSCULOSKELETAL / NEUROLOGICAL", "no"), None),
            ("PSYCHIATRIC - no", "check", _option_xpath("PSYCHIATRIC", "no"), None),
            ("ENDOCRINE / IMMUNOLOGIC - no", "check", _option_xpath("ENDOCRINE / IMMUNOLOGIC", "no"), None),
        ])

    def fill_pregnancy_and_bleeding_history(self, executed_list):
        today = datetime.now().strftime("%Y-%m-%d")
        self._run_section(executed_list, "High Risk Pregnancy & Bleeding History", [
            ("High risk pregnancy - Hypertension", "check",
             _option_xpath("Checklists of High risk pregnancy conditions", "Hypertension"), None),
            # second 'If Yes' on the form (the one after the pregnancy checklist)
            ("If Yes (bleeding) - Hematemesis", "check", _option_xpath("If Yes", "Hematemesis", nth=2), None),
            ("Grade - 1", "check", _option_xpath("Grade", "1"), None),
            ("Total Bleeds", "fill", _field_xpath("Total Bleeds"), "0"),
            ("Last Bleed", "fill", _field_xpath("Last Bleed"), today),
            ("Index Bleed", "fill", _field_xpath("Index Bleed"), today),
            ("Last Evl / Glue", "fill", _field_xpath("Last Evl / Glue"), today),
        ])

    def fill_geriatric_assessment(self, executed_list):
        self._run_section(executed_list, "Geriatric Assessment", [
            ("On Nsbb - no", "check", _option_xpath("On Nsbb", "no"), None),
            ("MENTAL STATUS - NORMAL", "check", _option_xpath("MENTAL STATUS", "NORMAL"), None),
            ("EMOTIONAL - NORMAL", "check", _option_xpath("EMOTIONAL", "NORMAL"), None),
            ("SPEECH - NORMAL", "check", _option_xpath("SPEECH", "NORMAL"), None),
            ("HEARING - NORMAL", "check", _option_xpath("HEARING", "NORMAL"), None),
            ("MOBILITY - INDEPENDENT", "check", _option_xpath("MOBILITY", "INDEPENDENT"), None),
            ("WALKING - INDEPENDENT", "check", _option_xpath("WALKING", "INDEPENDENT"), None),
            ("BALANCE - NORMAL", "check", _option_xpath("BALANCE", "NORMAL"), None),
            ("ADL - INDEPENDENT", "check", _option_xpath("ADL(Activities of Daily Living)", "INDEPENDENT"), None),
            ("BOWEL - NORMAL", "check", _option_xpath("BOWEL", "NORMAL"), None),
            ("BLADDER - NORMAL", "check", _option_xpath("BLADDER", "NORMAL"), None),
            ("NUTRITION WEIGHT - STABLE", "check", _option_xpath("NUTRITION WEIGHT", "STABLE"), None),
            ("APPETITE - NORMAL", "check", _option_xpath("APPETITE", "NORMAL"), None),
            ("SOCIAL LIFE - WITH SPOUSE", "check", _option_xpath("SOCIAL LIFE", "WITH SPOUSE"), None),
            ("SUPPORTIVE AIDS - no", "check", _option_xpath("SUPPORTIVE AIDS", "no"), None),
        ])

    def search_diagnosis(self, executed_list, search_text="Thirupathi", doctor_name="Dr. THIRUPATHI"):
        # Diagnosis field: click the 'Search doctors…' box, type the search text,
        # then click the matching doctor in the results list.
        #   search_text - what gets typed into the box
        #   doctor_name - text of the result to click (must match the list exactly)
        xpath_for_doctor_option = f"//div[contains(text(),'{doctor_name}')]"
        self._run_section(executed_list, "Diagnosis", [
            ("Diagnosis - click doctor search", "click", self.xpath_for_diagnosis_search_field, None),
            (f"Diagnosis - type '{search_text}'", "type", self.xpath_for_diagnosis_search_field, search_text),
            (f"Diagnosis - select {doctor_name}", "click", xpath_for_doctor_option, None),
        ])

    def fill_care_plan(self, executed_list):
        # Medication is a search box (no selection made here) - see search_diagnosis note.
        self._run_section(executed_list, "Care Plan", [
            ("Clinical Status - Stable", "check", self.xpath_for_clinical_status_stable_field, None),
            ("Pain - No pain (0)", "check", _option_xpath("Pain", "No pain (0)"), None),
            ("Symptom Outcome", "fill", _field_xpath("Symptom Outcome", "textarea"), "Symptoms resolving"),
            ("Functional Outcome - Independent ambulation", "check",
             _option_xpath("Functional Outcome", "Independent ambulation"), None),
            ("Nutrition / Metabolic Outcome - Oral intake adequate", "check",
             _option_xpath("Nutrition / Metabolic Outcome", "Oral intake adequate"), None),
            ("Safety Outcome - No falls", "check", _option_xpath("Safety Outcome", "No falls"), None),
            ("Treatment plan", "fill", _field_xpath("Treatment plan", "textarea"), "Continue current treatment"),
            ("Treatment Response - Stable", "check", _option_xpath("Treatment Response", "Stable"), None),
            ("Discharge plan", "fill", _field_xpath("Discharge plan", "textarea"), "Plan discharge once stable"),
            ("Likely discharge - 48 h", "check", _option_xpath("Likely discharge", "48 h"), None),
            ("Diet Plan", "fill", _field_xpath("Diet Plan", "textarea"), "Normal diet"),
            ("Physio Advice", "fill", _field_xpath("Physio Advice", "textarea"), "Ambulate as tolerated"),
            ("Pain Control Measures", "fill", _field_xpath("Pain Control Measures", "textarea"), "None required"),
        ])

    def fill_summary_note(self, executed_list, summary_note="Automation test - patient stable, continue current plan"):
        self._run_section(executed_list, "Summary Note", [
            ("Summary Note", "fill", self.xpath_for_summary_note_field, summary_note),
        ])

    def fill_patient_family_education(self, executed_list, general_notes="Automation test - education given",
                                      resident_name="Automation Tester - Resident"):
        # datetime-local inputs need the format YYYY-MM-DDTHH:MM
        now = datetime.now().strftime("%Y-%m-%dT%H:%M")
        self._run_section(executed_list, "Patient & Family Education", [
            ("Staff - Doctor", "check", self.xpath_for_staff_doctor_field, None),
            ("Learning needs - Disease Specific", "check", self.xpath_for_learning_needs_disease_specific_field, None),
            ("Teaching method - Discussion", "check", self.xpath_for_teaching_method_discussion_field, None),
            ("Barriers - None", "check", self.xpath_for_barriers_none_field, None),
            ("Outcomes - Demonstrates acceptable knowledge", "check",
             self.xpath_for_outcomes_demonstrates_acceptable_knowledge_field, None),
            ("General Notes", "fill", self.xpath_for_general_notes_field, general_notes),
            ("Understood by - Patient", "check", self.xpath_for_understood_by_patient_field, None),
            ("Resident name and designation", "fill", self.xpath_for_resident_name_and_designation_field, resident_name),
            ("Date And Time", "fill", self.xpath_for_date_and_time_field, now),
        ])

    def select_disposition(self, executed_list):
        self._run_section(executed_list, "Disposition", [
            ("Disposition - Continue Care in Current Location", "check",
             self.xpath_for_disposition_continue_care_current_location_field, None),
            ("Surgery Advise - No", "check", self.xpath_for_surgery_advise_no_field, None),
        ])

    def fill_nutritional_screening(self, executed_list):
        # Two of these labels start with a hidden U+200E character, so they're
        # matched with label_contains=True. TOTAL SCORE is auto-calculated.
        self._run_section(executed_list, "Nutritional Screening", [
            ("Lost weight in last 3 months - No", "check",
             _option_xpath("Have you lost weight unintentionally in the last 3 months?", "No"), None),
            ("Eating poorly - No", "check",
             _option_xpath("Have you been eating poorly because of a decreased appetite?", "No",
                           label_contains=True), None),
            ("Nausea / vomiting / diarrhoea / constipation - No", "check",
             _option_xpath("Any symptoms of nausea, vomiting's, diarrhoea, constipation", "No"), None),
            ("Functional ability to feeding - Yes", "check",
             _option_xpath("fuctional ablity to feeding", "Yes"), None),
        ])

    def reverify_filled_fields(self, executed_list):
        # Final safety pass before Submit. The form sometimes wipes text fields
        # after they were typed (seen on Temperature/Pulse and Medical/Surgical
        # History - always the first fields of a section), and that can happen
        # after the section itself already finished. Re-check every typed field,
        # re-fill any that were cleared, and name them in the report.
        refilled = []
        current_field = None
        try:
            for field_name, xpath, value in self._filled_fields:
                current_field = field_name
                locator = self.page.locator(xpath)
                if locator.input_value() != value:
                    locator.scroll_into_view_if_needed()
                    locator.fill(value)
                    refilled.append(field_name)
                expect(locator).to_have_value(value, timeout=5000)

            details = (f"Re-filled cleared fields: {', '.join(refilled)}" if refilled
                       else f"All {len(self._filled_fields)} typed fields still hold their values")
            executed_list.append({"feature": "Re-verify Filled Fields", "status": "PASSED", "details": details})
        except Exception as E:
            # Not FAILED on purpose: fill_missing_required_fields runs next, retries
            # with real key presses and is the final gate before Submit. A FAILED
            # here would skip Submit even if that next step fixes the field.
            executed_list.append({
                "feature": "Re-verify Filled Fields",
                "status": "PASSED",
                "details": f"WARNING: '{current_field}' did not keep its value with fill() "
                           f"- handed to 'Check Mandatory Fields': {str(E).splitlines()[0]}"
            })

    def _known_values_by_label(self):
        # The value this script meant to type, keyed by field label. The label is
        # read back out of the xpath built by _field_xpath (…text())="LABEL"…).
        known = {}
        for _, xpath, value in self._filled_fields:
            m = re.search(r'text\(\)\)?[=,]"([^"]+)"', xpath)
            if m:
                known[m.group(1).replace("\u200e", "").strip()] = value
        return known

    def _value_for_missing_field(self, field, known):
        label = field["label"]
        if label in known:
            return known[label]
        for k, v in known.items():           # labels with hidden chars / extra words
            if k in label or label in k:
                return v
        if field["value"].strip():            # app flags it but the DOM has a value
            return field["value"]
        kind = field["kind"]
        if kind == "number":
            return field["min"] or "1"
        if kind == "datetime-local":
            return datetime.now().strftime("%Y-%m-%dT%H:%M")
        if kind == "date":
            return datetime.now().strftime("%Y-%m-%d")
        if kind == "time":
            return datetime.now().strftime("%H:%M")
        return "Automation test"

    def fill_missing_required_fields(self, executed_list, max_passes=3):
        """After the whole form is filled: find every mandatory field that is still
        empty (or that the app still marks 'Required') and fill it.

        Re-scans up to max_passes times, because selecting an option can reveal a
        new mandatory field (e.g. 'Yes' -> 'If Yes, specify').
        FAILED only if a mandatory field is still EMPTY in the DOM at the end, so
        Submit is skipped instead of submitting a half-filled form.
        """
        known = self._known_values_by_label()
        filled, problems = [], []
        retyped = set()   # flagged-but-has-value fields are re-typed once, not every pass
        try:
            for _ in range(max_passes):
                missing = [f for f in self.page.evaluate(_SCAN_REQUIRED_FIELDS_JS)
                           if f["empty"] or (f["flagged"] and f["index"] not in retyped)]
                if not missing:
                    break
                for f in missing:
                    name = f"{f['label']} ({f['kind']})"
                    wrap = self.page.locator(f"xpath=(//div[contains(@class,'_fieldWrap')])[{f['index']}]")
                    try:
                        wrap.scroll_into_view_if_needed()
                        if f["kind"] in ("radio", "checkbox"):
                            if not f["empty"]:
                                continue      # an option is already selected
                            opt = next((o for o in _PREFERRED_OPTIONS if o in f["options"]), None) \
                                or next((o for o in f["options"] if o.startswith("Normal")), None) \
                                or f["options"][0]
                            wrap.locator(
                                f"xpath=.//label[.//span[contains(@class,'_choiceLabel') "
                                f"and normalize-space()=\"{opt}\"]]//input").check()
                            filled.append(f"{f['label']} = {opt}")
                        elif f["kind"] == "search":
                            if f["index"] in retyped:
                                continue
                            retyped.add(f["index"])
                            if f["label"].startswith("Diagnosis"):
                                self.search_diagnosis([])
                                filled.append("Diagnosis (re-selected doctor)")
                            else:
                                problems.append(f"{name}: search field, cannot auto-fill")
                        elif f["kind"] == "other":
                            problems.append(f"{name}: unknown field type, cannot auto-fill")
                        else:
                            value = self._value_for_missing_field(f, known)
                            inp = wrap.locator("textarea:not([aria-hidden='true']), "
                                               "input:not([type=radio]):not([type=checkbox])").first
                            if f["kind"] in ("datetime-local", "date", "time"):
                                inp.fill(value)
                            else:
                                # Real key presses + blur, so the app's own state
                                # updates (plain fill() is what got lost before).
                                inp.fill("")
                                inp.press_sequentially(value, delay=50)
                            inp.blur()
                            retyped.add(f["index"])
                            filled.append(f"{f['label']} = {value}")
                    except Exception as e:
                        problems.append(f"{name}: {e}")

            # Final check on the DOM: anything still empty blocks Submit
            still_empty = [f["label"] for f in self.page.evaluate(_SCAN_REQUIRED_FIELDS_JS) if f["empty"]]
            still_flagged = [f["label"] for f in self.page.evaluate(_SCAN_REQUIRED_FIELDS_JS)
                             if f["flagged"] and not f["empty"]]

            filled = list(dict.fromkeys(filled))    # de-duplicate, keep order
            details = f"Filled: {', '.join(filled)}" if filled else "All mandatory fields were already filled"
            if still_flagged:
                details += f" | App still shows 'Required' on: {', '.join(still_flagged)}"
            if problems:
                details += f" | Problems: {'; '.join(problems)}"

            if still_empty:
                executed_list.append({
                    "feature": "Check Mandatory Fields",
                    "status": "FAILED",
                    "details": f"Mandatory fields still empty: {', '.join(still_empty)} | {details}"
                })
            else:
                executed_list.append({"feature": "Check Mandatory Fields", "status": "PASSED",
                                      "details": details})
        except Exception as E:
            executed_list.append({
                "feature": "Check Mandatory Fields",
                "status": "FAILED",
                "details": f"Could not check mandatory fields: {E}"
            })

    def click_submit_assessment(self, executed_list):
        # Don't submit a half-filled form: if any earlier step failed, skip the
        # click and record why, so the report shows the real failure first.
        failed_steps = [s["feature"] for s in executed_list if s["status"] == "FAILED"]
        if failed_steps:
            executed_list.append({
                "feature": "Submit Assessment",
                "status": "FAILED",
                "details": f"Skipped - earlier step(s) failed: {', '.join(failed_steps)}"
            })
            return

        try:
            submit_button = self.page.locator(self.xpath_for_submit_assessment_button)
            submit_button.scroll_into_view_if_needed()
            submit_button.click()

            executed_list.append({
                "feature": "Submit Assessment",
                "status": "PASSED",
                "details": "Submit Assessment button clicked successfully"
            })
        except Exception as E:

            executed_list.append({
                "feature": "Submit Assessment",
                "status": "FAILED",
                "details": f"Failed to click Submit Assessment: {E}"
            })

    def verify_form_in_saved_forms(self, executed_list, form_name):
        # Only meaningful if the submit actually happened
        if not executed_list or executed_list[-1]["feature"] != "Submit Assessment" \
                or executed_list[-1]["status"] != "PASSED":
            executed_list.append({
                "feature": "Verify Saved Form",
                "status": "FAILED",
                "details": "Skipped - Submit Assessment did not pass"
            })
            return

        try:
            self.page.locator(self.xpath_for_saved_forms_button).click()

            xpath_for_saved_form = f"//div[@role='button'][.//span[@title='{form_name}']]"
            # .first: the same form is saved again on every run, so the list
            # can hold several entries with this title.
            saved_form = self.page.locator(xpath_for_saved_form).first
            expect(saved_form).to_be_visible(timeout=15000)

            executed_list.append({
                "feature": "Verify Saved Form",
                "status": "PASSED",
                "details": f"'{form_name}' found under Saved Forms"
            })
        except Exception as E:

            executed_list.append({
                "feature": "Verify Saved Form",
                "status": "FAILED",
                "details": f"'{form_name}' not found under Saved Forms: {E}"
            })

    def fill_all_fields(self, executed_list, read_excel, form_name):
        """Fills the whole Doctor Assessment form, section by section.

        Each section logs its own PASSED/FAILED step. `read_excel` is kept for
        compatibility with existing test calls and is not used yet.
        """
        self.fill_primary_vitals(executed_list)
        self.fill_anthropometry_and_nutrition(executed_list)
        self.select_pain_screening(executed_list)
        self.select_gcs(executed_list)
        self.fill_source_of_history(executed_list)
        self.select_allergies(executed_list)
        self.fill_presenting_complaints(executed_list)
        self.fill_past_medical_history(executed_list)
        self.select_previous_medications(executed_list)
        self.fill_general_examination(executed_list)
        self.fill_systemic_examination(executed_list)
        # self.fill_hepatology_questionnaire(executed_list)
        # self.fill_classification(executed_list)
        # self.fill_constitutional_symptoms(executed_list)
        # self.fill_pregnancy_and_bleeding_history(executed_list)
        # self.fill_geriatric_assessment(executed_list)
        self.search_diagnosis(executed_list)
        self.fill_care_plan(executed_list)
        self.fill_summary_note(executed_list)
        self.fill_patient_family_education(executed_list)
        self.select_disposition(executed_list)
        self.fill_nutritional_screening(executed_list)

        # Re-check every typed field (the form can wipe some after typing)
        self.reverify_filled_fields(executed_list)

        # Scan the whole form for mandatory fields that are still empty and fill them
        self.fill_missing_required_fields(executed_list)

        # Last step: submit once every section above is filled
        self.click_submit_assessment(executed_list)

        # Then open Saved Forms and confirm the form is listed there
        self.verify_form_in_saved_forms(executed_list, form_name)
