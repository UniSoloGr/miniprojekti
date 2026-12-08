*** Settings ***
Resource    resource.robot
Suite Setup    Open Application
Suite Teardown    Close Application

*** Test Cases ***
Source Removal Page Should Open
    ${stamp}=    Get Time    epoch
    ${title}=    Set Variable    Removal Page Test ${stamp}
    Create Test Source    ${title}
    Click    css=div[style*="background-color"]:has-text("Title: ${title}") a:has-text("Delete")
    Get Text    h2    ==    Delete source
    [Teardown]    Delete Test Source    ${title}

Cancel Source Removal
    ${stamp}=    Get Time    epoch
    ${title}=    Set Variable    Cancel Removal Test ${stamp}
    Create Test Source    ${title}
    Click    css=div[style*="background-color"]:has-text("Title: ${title}") a:has-text("Delete")
    Click    input[name="back"]
    Get Text    body    contains    ${title}
    [Teardown]    Delete Test Source    ${title}

Delete Source Successfully
    ${stamp}=    Get Time    epoch
    ${title}=    Set Variable    Delete Test Source ${stamp}
    Create Test Source    ${title}
    Click    css=div[style*="background-color"]:has-text("Title: ${title}") a:has-text("Delete")
    Click    input[name="remove"]
    Get Text    body    not contains    ${title}