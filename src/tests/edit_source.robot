*** Settings ***
Resource    resource.robot
Suite Setup    Open Application
Suite Teardown    Close Application

*** Test Cases ***
Edit Source Page Should Open
    ${stamp}=    Get Time    epoch
    ${title}=    Set Variable    Edit Page Test ${stamp}
    Create Test Source    ${title}
    Click    css=div[style*="background-color"]:has-text("Title: ${title}") a:has-text("Edit")
    Get Text    h1    ==    Edit reference
    Get Attribute    input[name="title"]    value    ==    ${title}
    [Teardown]    Delete Test Source    ${title}

Cancel Source Editing
    ${stamp}=    Get Time    epoch
    ${title}=    Set Variable    Cancel Edit Test ${stamp}
    Create Test Source    ${title}
    Click    css=div[style*="background-color"]:has-text("Title: ${title}") a:has-text("Edit")
    Fill Text    input[name="title"]    Changed Title
    Click    button[name="back"]
    Get Text    body    contains    ${title}
    Get Text    body    not contains    Changed Title
    [Teardown]    Delete Test Source    ${title}

Edit Source Successfully
    ${stamp}=    Get Time    epoch
    ${title}=    Set Variable    Edit Success Test ${stamp}
    ${updated_title}=    Set Variable    Updated Edit Test ${stamp}
    ${updated_key}=    Set Variable    updated_edit_${stamp}
    Create Test Source    ${title}
    Click    css=div[style*="background-color"]:has-text("Title: ${title}") a:has-text("Edit")
    Fill Text    input[name="title"]    ${updated_title}
    Fill Text    input[name="author"]    Updated Test Author
    Fill Text    input[name="year"]    2023
    Fill Text    input[name="citation_key"]    ${updated_key}
    Fill Text    input[name="publisher"]    Updated Publisher
    Click    text=Update reference
    Get Text    body    contains    ${updated_title}
    Get Text    body    contains    Updated Test Author
    [Teardown]    Delete Test Source    ${updated_title}
