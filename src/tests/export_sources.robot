*** Settings ***
Library     OperatingSystem
Resource    resource.robot
Suite Setup       Open Application
Suite Teardown    Close Application

*** Test Cases ***
Export Selected Button Toggles With Selection
    ${stamp}=    Get Time    epoch
    ${title1}=    Set Variable    Export State One ${stamp}
    ${title2}=    Set Variable    Export State Two ${stamp}
    Create Test Source    ${title1}
    Create Test Source    ${title2}

    Get Element States    css=#export-selected    contains    disabled

    ${cb1}=    Set Variable    css=div[style*="background-color"]:has-text("Title: ${title1}") .source-checkbox
    Check Checkbox    ${cb1}
    Get Element States    css=#export-selected    not contains    disabled

    Uncheck Checkbox    ${cb1}
    Get Element States    css=#export-selected    contains    disabled

    Check Checkbox    ${cb1}
    Get Element States    css=#export-selected    not contains    disabled
    Click    css=#unselect-all
    Get Element States    css=#export-selected    contains    disabled

    [Teardown]    Run Keywords    Delete Test Source    ${title1}    AND    Delete Test Source    ${title2}

Export Selected Downloads BibTeX File With Selected Sources Only
    ${stamp}=    Get Time    epoch
    ${selected_title}=      Set Variable    Export Selected ${stamp}
    ${unselected_title}=    Set Variable    Export Unselected ${stamp}
    Create Test Source    ${selected_title}
    Create Test Source    ${unselected_title}

    ${cb_selected}=    Set Variable    css=div[style*="background-color"]:has-text("Title: ${selected_title}") .source-checkbox
    Check Checkbox    ${cb_selected}

    ${dl_promise}=    Promise To Wait For Download
    Click    css=#export-selected
    ${download}=    Wait For    ${dl_promise}

    Should Be Equal    ${download.suggestedFilename}    references.bib
    ${content}=    Get File    ${download.saveAs}
    Should Contain    ${content}    @book{ExportSelected${stamp},
    Should Contain    ${content}    title = {${selected_title}}
    Should Not Contain    ${content}    ${unselected_title}
    Get Property    ${cb_selected}    checked    ==    ${True}

    [Teardown]    Run Keywords    Delete Test Source    ${selected_title}    AND    Delete Test Source    ${unselected_title}
