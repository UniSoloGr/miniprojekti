*** Settings ***
Resource    resource.robot
Test Setup    Open Application
Test Teardown    Close Application

*** Test Cases ***
Reject Future Year
    ${current_year}=    Evaluate    datetime.datetime.now().year    modules=datetime
    ${future_year}=    Evaluate    ${current_year} + 1
    Fill Required Fields    Test Source    Test Author    ${future_year}
    Fill Text    input[name="publisher"]    Test Publisher
    Fill Text    input[name="isbn"]    Test ISBN
    Submit Form
    Get Text    body    contains    Year cannot be in the future
    ${title}=    Get Property    input[name="title"]    value
    ${author}=    Get Property    input[name="author"]    value
    ${year}=    Get Property    input[name="year"]    value
    ${publisher}=    Get Property    input[name="publisher"]    value
    ${isbn}=    Get Property    input[name="isbn"]    value
    Should Be Equal As Strings    ${title}    Test Source
    Should Be Equal As Strings    ${author}    Test Author
    Should Be Equal As Strings    ${year}    ${future_year}
    Should Be Equal As Strings    ${publisher}    Test Publisher
    Should Be Equal As Strings    ${isbn}    Test ISBN

Reject Negative Year
    Fill Required Fields    Test Source    Test Author    -2020
    Submit Form
    Get Text    body    contains    Year cannot be a negative number

Reject Empty Title
    Fill Required Fields    ${EMPTY}    Test Author    2020
    Submit Form
    Get Text    body    contains    Title has to be filled

Reject Empty Author
    Fill Required Fields    Test Source    ${EMPTY}    2020
    Submit Form
    Get Text    body    contains    Author has to be filled

Reject Empty Year
    Fill Required Fields    Test Source    Test Author    ${EMPTY}
    Submit Form
    Get Text    body    contains    Year has to be filled
