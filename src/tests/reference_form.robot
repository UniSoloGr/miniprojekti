*** Settings ***
Resource    resource.robot

*** Test Cases ***
Reference Form Should Display Fields
    Open Application
    Click    a[href="/new_source"]
    Get Element    id=reference_type
    Get Element    id=title
    Get Element    id=author
    Get Element    id=year
    Get Element    id=citation_key
    Close Application

User Should Be Able To Add Custom Fields
    Open Application
    Click    a[href="/new_source"]
    Click    id=add-field
    Get Element Count    input[name="custom_field_names[]"]    ==    1
    Get Element Count    input[name="custom_field_values[]"]    ==    1
    Close Application

Reference Type Controls Optional Fields
    Open Application
    Click    a[href="/new_source"]
    Wait For Elements State    input[name="publisher"]    visible
    Wait For Elements State    input[name="journal"]    hidden
    Select Options By    select#reference_type    value    article
    Wait For Elements State    input[name="publisher"]    hidden
    Wait For Elements State    input[name="journal"]    visible
    Click    div[data-field="journal"] button.remove-field
    Get Element Count    input[name="journal"]    ==    0
    Close Application

Additional BibTeX Types Show Relevant Fields
    Open Application
    Click    a[href="/new_source"]
    Select Options By    select#reference_type    value    inproceedings
    Wait For Elements State    input[name="type_field_booktitle"]    visible
    Wait For Elements State    input[name="publisher"]    visible
    Wait For Elements State    input[name="journal"]    hidden
    Select Options By    select#reference_type    value    incollection
    Wait For Elements State    input[name="type_field_chapter"]    visible
    Select Options By    select#reference_type    value    phdthesis
    Wait For Elements State    input[name="type_field_school"]    visible
    Wait For Elements State    input[name="publisher"]    hidden
    Close Application