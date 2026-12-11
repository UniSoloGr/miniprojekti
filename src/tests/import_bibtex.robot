*** Settings ***
Library    OperatingSystem
Resource    resource.robot
Suite Setup    Open Application
Suite Teardown    Close Application

*** Test Cases ***
User Can Import BibTeX File Through Browser Picker
    ${stamp}=    Get Time    epoch
    ${title}=    Set Variable    Imported Study ${stamp}
    ${bib_path}=    Set Variable    ${TEMPDIR}/test_import_${stamp}.bib
    Create File    ${bib_path}    @book{study${stamp}, author = {Ada Lovelace}, title = {${title}}, year = {1843}}

    Go To    ${URL}/new_source
    Get Text    id=import-bibtex-button    ==    Import BibTeX
    Get Element Count    form[action="/import_source"] input[name="bibtex_file"]    ==    1
    Upload File By Selector    input[name="bibtex_file"]    ${bib_path}

    Get Text    body    contains    ${title}

    [Teardown]    Cleanup Imported Source    ${title}    ${bib_path}

*** Keywords ***
Cleanup Imported Source
    [Arguments]    ${title}    ${bib_path}
    Remove File    ${bib_path}
    Go To    ${URL}
    Click    css=div[style*="background-color"]:has-text("${title}") a:has-text("Delete")
    Click    input[name="remove"]
