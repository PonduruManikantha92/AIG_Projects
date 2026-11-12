# Doctor Assessment Form — `IP_PRISM_Doc_Assess_form.py`

This guide covers the page object that fills, submits and verifies the **Doctor ASSESSMENT Form**
in IP PRISM. It explains how the file works, how to change it, and every concept it uses.

- File: `Page_Objects/IP_PRISM_Doc_Assess_form.py`
- Class: `IPPrismDocAssessPage`
- Called from: `testcases/test_ip_prism.py` →
  `fill_all_fields(executed_list, read_excel, form_name)`
- Flowchart: [DOC_ASSESS_FLOWCHART.md](DOC_ASSESS_FLOWCHART.md)

---

## Contents

1. [What it does](#1-what-it-does)
2. [How the file is organised](#2-how-the-file-is-organised)
3. [The DOM pattern it relies on](#3-the-dom-pattern-it-relies-on)
4. [Sections and methods](#4-sections-and-methods)
5. [How to change it](#5-how-to-change-it)
6. [Concepts used — complete list](#6-concepts-used--complete-list)
7. [Known limits](#7-known-limits)
8. [Troubleshooting](#8-troubleshooting)

---

## 1. What it does

Once the form is open, `fill_all_fields`:

1. Fills **21 sections** of the form, top to bottom, with a *normal, stable patient*.
2. Clicks **Submit Assessment**, but only if every section passed.
3. Opens **Saved Forms** and checks the form appears there, but only if Submit passed.

Each step adds one PASSED or FAILED record to `executed_list`. The `conftest.py` teardown
writes these records to `Reports/execution_results.json` and fails the test if any record is
FAILED. `run_smoke.py` then emails them.

---

## 2. How the file is organised

| Layer | Code | Job |
|---|---|---|
| 1. Locator builders | `_label_predicate`, `_option_xpath`, `_field_xpath` (module-level functions) | Build XPaths that find **one field by its label**, then the input or option inside it |
| 2. Locator registry | `__init__` → `self.xpath_for_*` | Named locators, one per field or option, in the project's naming style |
| 3. Step engine | `_run_section(executed_list, section_name, steps)` | Runs a list of steps inside **one** try/except and writes **one** PASSED/FAILED record |
| 4. Section methods | `fill_primary_vitals` … `fill_nutritional_screening` | One method per section on screen. Each lists its steps as data |
| 5. Submit and verify | `click_submit_assessment`, `verify_form_in_saved_forms` | Final actions, each guarded and with its own try/except |
| Orchestrator | `fill_all_fields` | Calls everything in order |

A **step** is a 4-item tuple:

```python
(field_name,           action,  xpath,                        value)
("Pulse",              "fill",  self.xpath_for_Pulse_field,   "72")
("Pallor - no",        "check", self.xpath_for_pallor_no_field, None)
```

| `action` | Playwright call | Used for |
|---|---|---|
| `"fill"` | `locator.fill(value)` | text, number, date and datetime inputs, textareas |
| `"check"` | `locator.check()` | radio buttons and checkboxes. Also confirms the item got selected |
| `"click"` | `locator.click()` | buttons and dropdown or list options |
| `"type"` | `locator.press_sequentially(value, delay=100)` | search-as-you-type boxes (Diagnosis) |

---

## 3. The DOM pattern it relies on

Every field on this form (MUI-based) uses the same structure:

```html
<div class="_fieldWrap_ox8ox_2">                         <!-- one field -->
  <label class="_label_ox8ox_16">Pallor<span>*</span></label>
  <label>                                                <!-- one option -->
    <input type="radio" name=":rfm:" value="no">
    <span class="_choiceLabel_ox8ox_82">no</span>
  </label>
</div>
```

So every locator is built like this:

```
//div[contains(@class,'_fieldWrap')][.//label[normalize-space(text())="Pallor"]]   ← find the field
  //label[.//span[contains(@class,'_choiceLabel') and normalize-space()="no"]]//input  ← option inside it
```

That's why "no" under *Pallor* never gets mixed up with "no" under *Icterus*.

---

## 4. Sections and methods

Called in this order by `fill_all_fields`. All values are defaults for a normal patient.

| # | Method | Section on screen | Default choices |
|---|---|---|---|
| 1 | `fill_primary_vitals` | Primary Vitals | Temp 95, Pulse 72, RR 16, BP 120/80, SpO2 98, Room Air, Alert, remarks |
| 2 | `fill_anthropometry_and_nutrition` | Anthropometry & Nutrition | Height 170, Weight 70, Nutritional Status Normal |
| 3 | `select_gcs` | GCS | Spontaneously, Oriented, Obey Commands |
| 4 | `fill_source_of_history` | Source of History | Patient, Return to ICU No, Referred Doctor Nil |
| 5 | `select_allergies` | Allergies | No |
| 6 | `fill_presenting_complaints` | Presenting Complaints | complaint text |
| 7 | `fill_past_medical_history` | Past Medical History | 4 text areas |
| 8 | `select_previous_medications` | Previous Medications | NIL |
| 9 | `fill_general_examination` | General Examination | all "no" / Normal / Stable (20 fields) |
| 10 | `fill_systemic_examination` | Systemic Examination | Normal for all 14 systems |
| 11 | `fill_hepatology_questionnaire` | Special Assessments: Hepatology | no / NA / Complete / Good / Nil, today's date |
| 12 | `fill_classification` | Special Assessments: Classification | Child, Lesions 1, Intra Hepatic, NA |
| 13 | `fill_constitutional_symptoms` | Special Assessments: Constitutional | 1st "If Yes" Hematemesis, all others "no" |
| 14 | `fill_pregnancy_and_bleeding_history` | Special Assessments: Pregnancy & Bleeding | Hypertension, 2nd "If Yes" Hematemesis, Grade 1, dates |
| 15 | `fill_geriatric_assessment` | Special Assessments: Geriatric | NORMAL / INDEPENDENT / STABLE |
| 16 | `search_diagnosis` | Diagnosis | click box → type "Thirupathi" → pick "Dr. THIRUPATHI" |
| 17 | `fill_care_plan` | Care Plan | Stable, No pain, outcomes, plans (13 fields) |
| 18 | `fill_summary_note` | Summary Note | note text |
| 19 | `fill_patient_family_education` | Patient & Family Education | Doctor, Disease Specific, Discussion, None, now() |
| 20 | `select_disposition` | Disposition | Continue Care in Current Location, Surgery No |
| 21 | `fill_nutritional_screening` | Nutritional Screening | No, No, No, Yes |
| — | `click_submit_assessment` | Footer | Submit Assessment (skipped if anything failed) |
| — | `verify_form_in_saved_forms` | Saved Forms | `form_name` visible within 15 s |

`select_sepsis_screening` exists but is **not** called by default, because a normal patient has no
sepsis findings. Call it yourself for a sepsis scenario.

**Not filled (auto-calculated by the app):** Mean Arterial Pressure, MEWS Score, BMI, BSA,
GCS Score, Nutritional Screening TOTAL SCORE. They have locators, so they can be checked later.

---

## 5. How to change it

| I want to… | Do this |
|---|---|
| Change a typed value | Pass it in: `fill_primary_vitals(executed_list, pulse="88")` |
| Pick a different radio option | Swap the attribute, e.g. `self.xpath_for_pallor_no_field` → `self.xpath_for_pallor_yes_field` |
| Change an option in Special Assessments | Edit the option text in the step: `_option_xpath("Bleeder", "yes")`. It must match the screen exactly, including capitals |
| Add a field to a section | Add one tuple to that section's step list |
| Add a new section | New method calling `self._run_section(executed_list, "Name", [...])`, plus one line in `fill_all_fields` |
| Pick a different doctor | `search_diagnosis(executed_list, search_text="Ramesh", doctor_name="Dr. RAMESH")` |
| Skip a section | Comment out its line in `fill_all_fields` |

---

## 6. Concepts used — complete list

Each concept is listed with **where** it appears in this file.

### 6.1 Python — language basics

| Concept | Where / example |
|---|---|
| `import` / `from … import …` | `from datetime import datetime`, `from playwright.sync_api import Page, expect` |
| Module-level functions | `_label_predicate`, `_option_xpath`, `_field_xpath` sit outside the class, shared by all methods |
| Leading-underscore "private" convention | `_option_xpath`, `_run_section`: internal helpers, not meant to be called from tests |
| Function parameters | `def _option_xpath(field_label, option, nth=None, label_contains=False)` |
| Default parameter values | `nth=None`, `tag="input"`, `pulse="72"`, `search_text="Thirupathi"` |
| Keyword arguments | `_option_xpath("…", "No", label_contains=True)`, `_option_xpath("If Yes", "Hematemesis", nth=1)` |
| `None` as "not provided" | `nth=None`, step value `None` for check/click steps, `current_field = None` |
| `return` values | the helpers return XPath strings |
| Early `return` (guard clause) | `click_submit_assessment` and `verify_form_in_saved_forms` return straight after logging "Skipped" |
| Docstrings | `"""Radio/checkbox input for `option`…"""` in `_option_xpath`, `_field_xpath`, `fill_all_fields` |
| Comments | `# ---- PRIMARY VITALS ----` section banners, inline explanations |

### 6.2 Python — strings

| Concept | Where / example |
|---|---|
| f-strings | `f"//div[contains(@class,'_fieldWrap')][.//label[{...}]]"`, `f"Failed while filling '{current_field}': {E}"` |
| Expressions inside f-strings | `f"({xpath})[{nth}]"`, `f"{', '.join(failed_steps)}"` |
| Escaped quotes `\"` inside strings | `normalize-space(text())=\"{field_label}\"`: XPath uses `"` so labels containing `'` (e.g. *vomiting's*) still work |
| Mixing `'` and `"` quotes | Python strings in `"…"`, XPath literals in `'…'` or `\"…\"` |
| Implicit string concatenation | adjacent literals inside `( … )` join into one XPath: `(f"…" f"…")` |
| Unicode characters in strings | `°F`, `m²`, `…` (ellipsis), `≥`, and the hidden `U+200E` mark |
| `str.join` | `', '.join(failed_steps)` |
| String formatting of dates | `datetime.now().strftime("%Y-%m-%d")`, `"%Y-%m-%dT%H:%M"` |

### 6.3 Python — control flow and data

| Concept | Where / example |
|---|---|
| `if` / `else` | `_label_predicate`: exact vs contains |
| Conditional (ternary) expression | `return f"({xpath})[{nth}]" if nth else xpath`, `target = "textarea[…]" if tag == "textarea" else "input"` |
| `if` / `elif` dispatch | `_run_section` picks `fill` / `check` / `click` / `type` |
| `for` loop | `for field_name, action, xpath, value in steps:` |
| Tuple unpacking in a loop | the 4 values of each step are unpacked in the `for` line |
| Tuples | each step `("Pulse", "fill", xpath, "72")` |
| Lists | the steps list passed to `_run_section` |
| List of tuples (steps as data) | every section method |
| Dictionaries | the record `{"feature": …, "status": …, "details": …}` |
| `list.append` | `executed_list.append({...})` |
| List comprehension with a filter | `[s["feature"] for s in executed_list if s["status"] == "FAILED"]` |
| Truthiness of a list | `if failed_steps:` (an empty list counts as False) |
| Negative indexing | `executed_list[-1]` is the latest record |
| Boolean operators | `not executed_list or … != … or … != …` |
| Comparison operators | `==`, `!=` |
| Line continuation `\` | the multi-line `if` in `verify_form_in_saved_forms` |
| Mutable argument shared by reference | `executed_list` is the same list object across all methods and the test, so appends are visible everywhere |

### 6.4 Python — error handling

| Concept | Where / example |
|---|---|
| `try` / `except Exception as E` | `_run_section`, `click_submit_assessment`, `verify_form_in_saved_forms` |
| Catch, log, continue (soft failure) | errors are written to `executed_list` instead of crashing the test |
| Tracking "where it broke" | `current_field` is set before each step, so the error names the field |
| Using the exception message | `{E}` in the `details` text |

### 6.5 Python — object-oriented programming

| Concept | Where / example |
|---|---|
| Class | `class IPPrismDocAssessPage:` |
| Constructor `__init__` | builds every locator once per page object |
| `self` and instance attributes | `self.page`, `self.xpath_for_temperature_field`, … |
| Instance methods | `fill_primary_vitals(self, executed_list, …)` |
| Calling one method from another | `fill_all_fields` → `self.fill_primary_vitals(...)`; sections → `self._run_section(...)` |
| Composition | the page object **has a** Playwright `Page` (`self.page = page`) |
| Type hints | `def __init__(self, page: Page)` |

### 6.6 Python — standard library

| Concept | Where / example |
|---|---|
| `datetime.now()` | today's date or time for date fields |
| `strftime` format codes | `%Y-%m-%d` for `type="date"`, `%Y-%m-%dT%H:%M` for `type="datetime-local"` |

### 6.7 XPath

| Concept | Where / example |
|---|---|
| Relative path `//` (descendant anywhere) | `//div[...]`, `//button[...]`, `//input[...]` |
| Descendant axis inside a predicate `.//` | `[.//label[...]]`, `[.//span[...]]` = "has a descendant that…" |
| Predicates `[ … ]` | filter nodes by a condition |
| Nested predicates | `//div[ .//label[ … ] ]//label[ .//span[ … ] ]//input` |
| Attribute tests `@` | `@class`, `@placeholder`, `@title`, `@role`, `@aria-hidden` |
| `contains(@class, '…')` | `_fieldWrap`, `_choiceLabel`: survives CSS-module hash suffixes like `_ox8ox_2` |
| `normalize-space()` | trims and collapses spaces: `normalize-space()="no"`, `//button[normalize-space()='Submit Assessment']` |
| `text()` vs `.` | `normalize-space(text())` reads only the label's own text, so the required `<span>*</span>` is ignored |
| `contains(text(), …)` | partial match: `//div[contains(text(),'Dr. THIRUPATHI')]`, and `label_contains=True` |
| `and` in predicates | `contains(@class,'_choiceLabel') and normalize-space()="no"` |
| `not(…)` | `textarea[not(@aria-hidden='true')]` skips MUI's hidden auto-size textarea |
| Positional index on a grouped expression | `(xpath)[1]`, `(xpath)[2]` for the two "If Yes" fields |
| Exact vs partial matching | `=` for exact labels; `contains` only where needed (hidden characters, doctor list) |
| Case sensitivity | "If Yes" ≠ "IF Yes", "Eye" ≠ "EYE": both used deliberately |
| Anchor / label-scoped locators | find the field by label first, then the control inside it (section 3) |

### 6.8 Playwright (sync API)

| Concept | Where / example |
|---|---|
| `Page` object | `self.page`, injected by the `pytest-playwright` `page` fixture |
| `page.locator(selector)` | XPath strings starting with `//` or `(` are detected as XPath automatically |
| Lazy locators | building a locator doesn't search the page; the search happens on the action |
| Auto-waiting / actionability | `fill`, `check`, `click` wait until the element is visible, enabled and editable (30 s default) |
| Strict mode | an action fails if the locator matches more than one element, which is why locators are scoped and `.first` / `nth` are used |
| `locator.fill(value)` | inputs and textareas. Clears the field first |
| `locator.check()` | radios and checkboxes. Clicks, then confirms the item is checked |
| `locator.click()` | buttons, the search box, dropdown options |
| `locator.press_sequentially(text, delay=100)` | real key presses, like Selenium `send_keys`, so search-as-you-type reacts |
| `locator.scroll_into_view_if_needed()` | before clicking Submit at the bottom of a long form |
| `locator.first` | picks the first of several matching Saved Forms entries |
| `expect(locator).to_be_visible(timeout=15000)` | web-first assertion that retries until visible or until the 15 s timeout |
| Input type rules | `type="number"` won't accept text; `type="date"` needs `YYYY-MM-DD`; `datetime-local` needs `YYYY-MM-DDTHH:MM` |

### 6.9 Test design and framework patterns

| Concept | Where / example |
|---|---|
| Page Object Model (POM) | all locators and actions for this form live in one class; the test only calls methods |
| Separation of concerns | builders → registry → engine → sections → orchestrator |
| DRY (Don't Repeat Yourself) | one try/except in `_run_section` instead of 21 copies; 2 helpers instead of ~200 handwritten XPaths |
| Data-driven steps | each section is a list of `(name, action, xpath, value)` tuples |
| Command dispatch | the `action` string selects which Playwright call runs |
| Orchestrator / facade method | `fill_all_fields` is the single entry point the test calls |
| Shared step log | `executed_list` (a pytest fixture) collects records across all page objects |
| Uniform record schema | `{"feature", "status": "PASSED"/"FAILED", "details"}`, the same shape used by every page object |
| Soft failure, hard verdict | steps log and continue; `conftest.py` teardown fails the test if any record is FAILED |
| Guard clauses before irreversible actions | Submit only if nothing failed; Verify only if Submit passed |
| Safe defaults | a normal, stable patient by default; values can be overridden via parameters |
| Test data from Excel | `form_name` flows Excel → `test_ip_prism.py` → `fill_all_fields` → `verify_form_in_saved_forms` |
| Read-only fields excluded | auto-calculated fields have locators but no actions |
| Escape hatches in helpers | `nth=` for duplicates, `label_contains=` for hidden characters, `tag=` for textarea |
| Two locator styles | named attributes for core sections; inline builders for ~200 Special Assessment options |

### 6.10 Web, DOM and MUI details handled

| Concept | Where / example |
|---|---|
| MUI form components | radios and checkboxes are `<input>` elements inside `<label>`, with text in a `_choiceLabel` span |
| CSS-module class names | `_fieldWrap_ox8ox_2`: matched with `contains` because the hash can change between builds |
| Required-field marker | `<span class="_required…">*</span>` inside the label (ignored via `text()`) |
| Hidden duplicate textarea | MUI auto-size `<textarea aria-hidden="true">` (excluded) |
| Invisible Unicode mark | `U+200E` at the start of two Nutritional Screening labels (`label_contains=True`) |
| Duplicate labels on one page | two "If Yes", two "ENT", "Cryptogenic" twice (`nth` / exact text) |
| Typos in app labels | "Opthalmology", "fuctional ablity to feeding", "oxygen dependant": matched as spelled |
| Search-as-you-type widgets | Diagnosis: click → type key by key → click result |
| Disabled / read-only inputs | auto-calculated fields carry `disabled` / `readonly` |

---

## 7. Known limits

- `read_excel` is passed in but not used yet. Field values are code defaults, not Excel-driven.
- The Saved Forms check proves *a* form with that title exists, not that *this run* created it.
- Medication search, Add Diagnosis, Lab & Radiology and Referral popups aren't automated.
- `select_sepsis_screening` isn't called by default.

## 8. Troubleshooting

| Error in the report | Likely cause | Fix |
|---|---|---|
| `strict mode violation … resolved to 2 elements` | label + option appears twice | use `nth=1` / `nth=2`, or a more specific label |
| `Timeout 30000ms exceeded` on one field | label text differs from the screen (spelling, capitals, hidden character) | copy the label text exactly from the page; try `label_contains=True` |
| `Cannot type text into input[type=number]` | text value passed to a number field | pass digits only |
| Date field stays empty | wrong date format | `YYYY-MM-DD` for date, `YYYY-MM-DDTHH:MM` for datetime-local |
| `Submit Assessment: Skipped – earlier step(s) failed` | a section failed earlier | fix the first FAILED step listed |
| `Verify Saved Form … not found` | form not saved, or title differs from `form_name` | check the `Form_name` value in Excel matches the entry's title exactly |
