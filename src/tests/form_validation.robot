*** Settings ***
Resource    resource.robot
Test Setup    Open Application
Test Teardown    Close Application

*** Test Cases ***
Reject Future Year
    ${current_year}=    Evaluate    datetime.datetime.now().year    modules=datetime
    ${future_year}=    Evaluate    ${current_year} + 1
    Fill Required Fields    Test Source    Test Author    ${future_year}
    Select Options By    select#reference_type    value    article
    Fill Text    input[name="publisher"]    Test Publisher
    Fill Text    input[name="isbn"]    Test ISBN
    Click    button#add-field
    Fill Text    input[name="custom_field_names[]"]    Citation
    Fill Text    input[name="custom_field_values[]"]    10.123/example
    Submit Form
    Get Text    body    contains    Year cannot be in the future
    ${reference_type}=    Get Property    select#reference_type    value
    ${title}=    Get Property    input[name="title"]    value
    ${author}=    Get Property    input[name="author"]    value
    ${year}=    Get Property    input[name="year"]    value
    ${publisher}=    Get Property    input[name="publisher"]    value
    ${isbn}=    Get Property    input[name="isbn"]    value
    ${custom_name}=    Get Property    input[name="custom_field_names[]"]    value
    ${custom_value}=    Get Property    input[name="custom_field_values[]"]    value
    Should Be Equal    ${reference_type}    article
    Should Be Equal    ${title}    Test Source
    Should Be Equal    ${author}    Test Author
    Should Be Equal As Strings    ${year}    ${future_year}
    Should Be Equal    ${publisher}    Test Publisher
    Should Be Equal    ${isbn}    Test ISBN
    Should Be Equal    ${custom_name}    Citation
    Should Be Equal    ${custom_value}    10.123/example

Reject Negative Year
    Fill Required Fields    Test Source    Test Author    -2020
    Submit Form
    Get Text    body    contains    Year cannot be a negative number

Reject Empty Title
    Fill Required Fields    ${EMPTY}    Test Author    2020
    Submit Form
    Get Text    body    contains    Title must be filled

Reject Empty Author
    Fill Required Fields    Test Source    ${EMPTY}    2020
    Submit Form
    Get Text    body    contains    Author must be filled

Reject Empty Year
    Fill Required Fields    Test Source    Test Author    ${EMPTY}
    Submit Form
    Get Text    body    contains    Year must be filled
