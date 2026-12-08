*** Settings ***
Resource    resource.robot
Suite Setup    Open Application
Suite Teardown    Close Application

*** Test Cases ***
Individual Checkbox Selection Updates Live Counter
    ${stamp}=    Get Time    epoch
    ${title1}=    Set Variable    Bulk Counter One ${stamp}
    ${title2}=    Set Variable    Bulk Counter Two ${stamp}
    Create Test Source    ${title1}
    Create Test Source    ${title2}

    ${total}=    Get Element Count    css=.source-checkbox
    Get Text    css=#selected-count    ==    0 / ${total} selected

    ${cb1}=    Set Variable    css=div[style*="background-color"]:has-text("Title: ${title1}") .source-checkbox
    Check Checkbox    ${cb1}
    Get Text    css=#selected-count    ==    1 / ${total} selected

    Uncheck Checkbox    ${cb1}
    Get Text    css=#selected-count    ==    0 / ${total} selected

    [Teardown]    Run Keywords    Delete Test Source    ${title1}    AND    Delete Test Source    ${title2}

Select All Partial Indeterminate Unselect All And Button States
    ${stamp}=    Get Time    epoch
    ${title1}=    Set Variable    Bulk State One ${stamp}
    ${title2}=    Set Variable    Bulk State Two ${stamp}
    Create Test Source    ${title1}
    Create Test Source    ${title2}

    ${total}=    Get Element Count    css=.source-checkbox
    Get Element States    css=#unselect-all    contains    disabled
    Get Element States    css=#delete-selected    contains    disabled

    ${cb1}=    Set Variable    css=div[style*="background-color"]:has-text("Title: ${title1}") .source-checkbox
    Check Checkbox    ${cb1}
    Get Property    css=#select-all    checked    ==    ${False}
    Get Property    css=#select-all    indeterminate    ==    ${True}
    Get Element States    css=#unselect-all    not contains    disabled
    Get Element States    css=#delete-selected    not contains    disabled

    Click    css=#select-all
    Get Property    css=#select-all    checked    ==    ${True}
    Get Property    css=#select-all    indeterminate    ==    ${False}
    Get Text    css=#selected-count    ==    ${total} / ${total} selected

    Click    css=#unselect-all
    Get Property    css=#select-all    checked    ==    ${False}
    Get Property    css=#select-all    indeterminate    ==    ${False}
    Get Text    css=#selected-count    ==    0 / ${total} selected
    Get Element States    css=#unselect-all    contains    disabled
    Get Element States    css=#delete-selected    contains    disabled

    [Teardown]    Run Keywords    Delete Test Source    ${title1}    AND    Delete Test Source    ${title2}

Cancel Bulk Delete Preserves Selected Sources
    ${stamp}=    Get Time    epoch
    ${title1}=    Set Variable    Bulk Cancel One ${stamp}
    ${title2}=    Set Variable    Bulk Cancel Two ${stamp}
    Create Test Source    ${title1}
    Create Test Source    ${title2}

    Check Checkbox    css=div[style*="background-color"]:has-text("Title: ${title1}") .source-checkbox
    Check Checkbox    css=div[style*="background-color"]:has-text("Title: ${title2}") .source-checkbox
    Click    css=#delete-selected

    Get Text    h2    ==    Delete sources
    Get Text    body    contains    Are you sure you want to delete 2 sources?
    Click    input[name="back"]

    Get Text    body    contains    ${title1}
    Get Text    body    contains    ${title2}

    [Teardown]    Run Keywords    Delete Test Source    ${title1}    AND    Delete Test Source    ${title2}

Confirm Bulk Delete Removes Only Selected Sources
    ${stamp}=    Get Time    epoch
    ${title1}=    Set Variable    Bulk Delete One ${stamp}
    ${title2}=    Set Variable    Bulk Delete Two ${stamp}
    ${title3}=    Set Variable    Bulk Keep Three ${stamp}
    Create Test Source    ${title1}
    Create Test Source    ${title2}
    Create Test Source    ${title3}

    Check Checkbox    css=div[style*="background-color"]:has-text("Title: ${title1}") .source-checkbox
    Check Checkbox    css=div[style*="background-color"]:has-text("Title: ${title2}") .source-checkbox
    Click    css=#delete-selected

    Get Text    body    contains    Are you sure you want to delete 2 sources?
    Click    input[name="remove"]

    Get Text    body    not contains    ${title1}
    Get Text    body    not contains    ${title2}
    Get Text    body    contains    ${title3}

    [Teardown]    Delete Test Source    ${title3}
