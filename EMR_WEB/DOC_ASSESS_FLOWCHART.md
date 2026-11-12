# Doctor Assessment Form — Flowcharts

Flowcharts for `Page_Objects/IP_PRISM_Doc_Assess_form.py`.
GitLab renders these Mermaid blocks as diagrams. You can also preview them in
[mermaid.live](https://mermaid.live) by pasting only the code between the ```` ```mermaid ```` fences.

See [DOC_ASSESS_README.md](DOC_ASSESS_README.md) for the full explanation and the list of concepts.

---

## 1. End-to-end flow (`fill_all_fields`)

```mermaid
flowchart TD
    Start(["test_ip_prism.py calls<br/>fill_all_fields(executed_list, read_excel, form_name)"])

    subgraph SECTIONS["21 form sections, top to bottom - each one calls _run_section"]
        direction TB
        S1["1 fill_primary_vitals"] --> S2["2 fill_anthropometry_and_nutrition"]
        S2 --> S3["3 select_gcs"]
        S3 --> S4["4 fill_source_of_history"]
        S4 --> S5["5 select_allergies"]
        S5 --> S6["6 fill_presenting_complaints"]
        S6 --> S7["7 fill_past_medical_history"]
        S7 --> S8["8 select_previous_medications"]
        S8 --> S9["9 fill_general_examination"]
        S9 --> S10["10 fill_systemic_examination"]
        S10 --> S11["11 fill_hepatology_questionnaire"]
        S11 --> S12["12 fill_classification"]
        S12 --> S13["13 fill_constitutional_symptoms"]
        S13 --> S14["14 fill_pregnancy_and_bleeding_history"]
        S14 --> S15["15 fill_geriatric_assessment"]
        S15 --> S16["16 search_diagnosis<br/>click, type Thirupathi, pick doctor"]
        S16 --> S17["17 fill_care_plan"]
        S17 --> S18["18 fill_summary_note"]
        S18 --> S19["19 fill_patient_family_education"]
        S19 --> S20["20 select_disposition"]
        S20 --> S21["21 fill_nutritional_screening"]
    end

    Start --> S1
    S21 --> G1{"Any record in executed_list<br/>with status FAILED?"}

    G1 -- Yes --> SkipSub["Log: Submit Assessment FAILED<br/>Skipped - earlier step(s) failed"]
    G1 -- No --> Sub["Scroll to Submit Assessment<br/>and click it"]
    Sub --> SubOK{"Click succeeded?"}
    SubOK -- Yes --> SubPass["Log: Submit Assessment PASSED"]
    SubOK -- No --> SubFail["Log: Submit Assessment FAILED<br/>with error message"]

    SkipSub --> G2
    SubPass --> G2
    SubFail --> G2

    G2{"Last record is<br/>Submit Assessment PASSED?"}
    G2 -- No --> SkipVer["Log: Verify Saved Form FAILED<br/>Skipped - Submit did not pass"]
    G2 -- Yes --> Saved["Click Saved Forms button"]
    Saved --> Wait{"Entry with title = form_name<br/>visible within 15 s?"}
    Wait -- Yes --> VerPass["Log: Verify Saved Form PASSED"]
    Wait -- No --> VerFail["Log: Verify Saved Form FAILED"]

    SkipVer --> End
    VerPass --> End
    VerFail --> End
    End(["Return to test.<br/>conftest.py teardown writes execution_results.json<br/>and fails the test if any record is FAILED"])
```

---

## 2. Inside one section (`_run_section`)

Every section method builds a list of steps and passes it here.

```mermaid
flowchart TD
    A(["Section method, e.g. fill_primary_vitals<br/>builds steps = list of tuples<br/>(field_name, action, xpath, value)"])
    A --> B["_run_section(executed_list, section_name, steps)<br/>current_field = None"]
    B --> T["try:"]
    T --> L{"Next step in steps?"}
    L -- "No more steps" --> P["Append record<br/>status PASSED<br/>details: section filled successfully"]
    L -- Yes --> C["current_field = field_name<br/>locator = page.locator(xpath)"]
    C --> D{"action?"}
    D -- fill --> F["locator.fill(value)<br/>text, number, date, textarea"]
    D -- check --> K["locator.check()<br/>radio or checkbox"]
    D -- click --> CL["locator.click()<br/>button or list option"]
    D -- type --> TY["locator.press_sequentially(value, delay=100)<br/>search-as-you-type"]
    F --> OK{"Action succeeded<br/>within 30 s?"}
    K --> OK
    CL --> OK
    TY --> OK
    OK -- Yes --> L
    OK -- "No, exception raised" --> X["except Exception as E:<br/>Append record<br/>status FAILED<br/>details: Failed while filling current_field + E"]
    P --> R(["Return to fill_all_fields<br/>next section runs"])
    X --> R
```

> If one field fails, the rest of **that section** is skipped, but the **next section still runs**.
> The FAILED record names the exact field.

---

## 3. How a locator is built (`_option_xpath` / `_field_xpath`)

```mermaid
flowchart LR
    In(["field_label, option,<br/>nth, label_contains, tag"])
    In --> LP{"label_contains?"}
    LP -- "False (default)" --> EX["Exact label match<br/>normalize-space(text()) = label"]
    LP -- True --> CT["Partial label match<br/>contains(normalize-space(text()), label)<br/>for hidden U+200E characters"]

    EX --> FW["Find the field wrapper<br/>//div[contains(@class,'_fieldWrap')]<br/>that has that label"]
    CT --> FW

    FW --> KIND{"Which helper?"}
    KIND -- "_option_xpath" --> OPT["Inside it, the label whose<br/>_choiceLabel span = option<br/>then its input"]
    KIND -- "_field_xpath" --> TAG{"tag?"}
    TAG -- input --> INP["Inside it: //input"]
    TAG -- textarea --> TXA["Inside it: //textarea<br/>not aria-hidden<br/>skips MUI hidden copy"]

    OPT --> NTH{"nth given?"}
    NTH -- No --> OUT(["XPath string"])
    NTH -- "Yes, e.g. 2" --> WRAP["Wrap as (xpath)[nth]<br/>for duplicated labels such as If Yes"]
    WRAP --> OUT
    INP --> OUT
    TXA --> OUT
```

---

## 4. Where this file sits in the whole run

```mermaid
flowchart LR
    RS["run_smoke.py"] --> PY["pytest<br/>test_ip_prism.py"]
    PY --> LG["login_page fixture<br/>conftest.py"]
    LG --> IP["IP_PRISM.py<br/>open IP PRISM, search patient,<br/>select episode"]
    IP --> FM["IP_PRISM_Forms.py<br/>open Forms, search form_name,<br/>open the form"]
    FM --> DA["IP_PRISM_Doc_Assess_form.py<br/>fill_all_fields:<br/>21 sections, Submit, Verify"]
    DA --> EL[("executed_list")]
    IP --> EL
    FM --> EL
    LG --> EL
    EL --> TD["conftest.py teardown<br/>execution_results.json<br/>fail test if any FAILED"]
    TD --> HTML["pytest-html<br/>smoke_report.html"]
    HTML --> ML["send_mail.py<br/>Outlook email with summary"]
```

---

## Updating these diagrams

When you add, remove or reorder a section in `fill_all_fields`, update **diagram 1** in the same commit.
Keep labels in double quotes, and use `<br/>` for line breaks.
