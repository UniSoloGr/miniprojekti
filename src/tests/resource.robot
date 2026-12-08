*** Settings ***
Library    Browser

*** Variables ***
${URL}    http://localhost:5001

*** Keywords ***
Open Application
    New Browser    chromium    headless=True
    New Page    ${URL}

Close Application
    Close Browser

Fill Required Fields
    [Arguments]    ${title}    ${author}    ${year}
    New Page    ${URL}/new_source
    Fill Text    input[name="title"]    ${title}
    Fill Text    input[name="author"]    ${author}
    Fill Text    input[name="year"]    ${year}
    Fill Text    input[name="citation_key"]    form-validation-key

Submit Form
    Click    form[action="/add_source"] button[type="submit"]

Create Test Source
    [Arguments]    ${title}
    Go To    ${URL}/new_source
    Fill Text    input[name="title"]    ${title}
    Fill Text    input[name="author"]    Test Author
    Fill Text    input[name="year"]    2024
    Fill Text    input[name="citation_key"]    ${title}
    Click    form[action="/add_source"] button[type="submit"]

Delete Test Source
    [Arguments]    ${title}
    Go To    ${URL}
    ${exists}=    Run Keyword And Return Status
    ...    Wait For Elements State
    ...    css=div[style*="background-color"]:has-text("Title: ${title}") a:has-text("Delete")
    ...    visible
    ...    timeout=3s
    IF    ${exists}
        Click    css=div[style*="background-color"]:has-text("Title: ${title}") a:has-text("Delete")
        Click    input[name="remove"]
    END