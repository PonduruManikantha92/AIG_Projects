# EMR_WEB — Framework Flowchart

End-to-end execution flow of the smoke framework, from `run_smoke.py` through the login
fixture, the test, result logging, and the Outlook email report.

> This diagram uses [Mermaid](https://mermaid.js.org/), which GitLab renders directly in
> the Markdown preview. **Keep it in sync with the code** — when you add a test, a page
> object, or change the flow, update the diagram below in the same commit.

```mermaid
flowchart TD
    Start([Run: python run_smoke.py]) --> Clear[Delete old Reports/execution_results.json]
    Clear --> Spawn["subprocess.run: launch pytest<br/>-m smoke, Edge channel, headed<br/>--html Reports/smoke_report.html"]

    Spawn --> Collect[pytest collects test_ip_prism.py::test_ip_prism_page]
    Collect --> Fixtures{Resolve fixtures}

    Fixtures --> ReadExcel["read_excel fixture<br/>pd.read_excel(TestData/TestData.xlsx)<br/>returns DataFrame"]
    Fixtures --> ExecList["executed_list fixture<br/>yields empty list []"]

    ReadExcel --> LoginFix
    ExecList --> LoginFix

    subgraph LOGIN["login_page fixture (full login flow)"]
        direction TB
        LoginFix["phone = read_excel['Phone_number'].dropna().iloc[1]"] --> OpenPage["OneAigLoginPage.open_login_page()<br/>page.goto(login URL)<br/>expect(url).to_have_url(/oneaig/)"]
        OpenPage --> EnterPhone["enter_phone_number(phone)<br/>locator.fill + expect value"]
        EnterPhone --> ReqOTP["click_request_otp_button()<br/>with page.expect_response(GenerateOTP endpoint)<br/>click 'Request OTP'"]
        ReqOTP --> ValidateReq["Validate request/response:<br/>url, method, post_data, headers, status"]
        ValidateReq --> EnterOTP["enter_otp()<br/>fill 6 numeric boxes with '1'"]
        EnterOTP --> Submit["click_submit_button()<br/>with page.expect_response(EmployeeProfile endpoint)<br/>click 'Submit'"]
        Submit --> AssertSubmit["assert status == 200<br/>assert method == GET"]
    end

    AssertSubmit --> TestBody["TEST BODY: test_ip_prism_page<br/>IPPrismPage.click_open_the_ip_prism()<br/>click IP PRISM 'View' button"]

    OpenPage -. appends PASS/FAIL .-> Records[(executed_list<br/>step records)]
    EnterPhone -. appends .-> Records
    ReqOTP -. appends .-> Records
    EnterOTP -. appends .-> Records
    Submit -. appends .-> Records
    TestBody -. appends .-> Records

    TestBody --> Teardown["executed_list teardown<br/>(after yield)"]
    Records --> Teardown

    Teardown --> WriteJSON["Append records to<br/>Reports/execution_results.json"]
    Teardown --> Summary[Print Executed Steps Summary]
    Teardown --> FailCheck{Any step FAILED?}
    FailCheck -- Yes --> PytestFail["pytest.fail(pytrace=False)<br/>test marked FAILED"]
    FailCheck -- No --> PytestPass[Test PASSED]

    PytestFail --> HtmlReport[pytest-html writes<br/>Reports/smoke_report.html]
    PytestPass --> HtmlReport

    HtmlReport --> BackToRunner["Back in run_smoke.py<br/>read execution_results.json<br/>count passed / failed<br/>status = exit code == 0 ? PASSED : FAILED"]

    BackToRunner --> Mail["Utilities/send_mail.py<br/>send_smoke_test_mail()"]

    subgraph EMAIL["Outlook email (Windows + pywin32)"]
        direction TB
        Mail --> WaitReport[Wait until smoke_report.html is stable]
        WaitReport --> BuildHtml["Build HTML summary table<br/>(feature / status / details)"]
        BuildHtml --> Outlook["win32com Outlook:<br/>set To/CC/Subject/HTMLBody<br/>attach smoke_report.html"]
        Outlook --> Send[mail.Send]
    end

    Send --> Done([End])

    %% supporting API contract constants
    APIconst["api/generate_otp_api.py<br/>api/employee_profile_api.py<br/>(ENDPOINT + METHOD constants)"] -. used by response matchers .-> ReqOTP
    APIconst -. used by response matchers .-> Submit
```

---

## How to update this diagram

The diagram is plain-text Mermaid, so edit it like code:

1. Edit the ```` ```mermaid ```` block above to reflect the change (new node per new step,
   new subgraph per new page object / major flow).
2. Preview it — VS Code / Kiro with a Mermaid extension, or push and view on GitLab, or
   paste into the [Mermaid Live Editor](https://mermaid.live/).
3. Commit the diagram change **together** with the code change it describes, so the
   flowchart never drifts out of date.

### Quick Mermaid cheat-sheet for this file

- `A --> B` solid arrow (normal flow).
- `A -. label .-> B` dotted arrow (side effect, e.g. "appends record").
- `A{Decision}` diamond for a branch; label the outgoing edges `-- Yes -->` / `-- No -->`.
- `A([Rounded])` start/end; `A[(Store)]` a data store (the results list/file).
- `subgraph NAME[" Title "] ... end` groups related steps.
- Use `<br/>` for line breaks inside a node label.
