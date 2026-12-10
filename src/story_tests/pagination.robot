*** Settings ***
Resource  resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset References

*** Test Cases ***
Ten references fit on one page
    Add Page References  10
    Go To  ${HOME_URL}
    Get Element Count  .references > li  ==  10
    Get Element Count  a >> text=Next  ==  0

Eleven references are split across two navigable pages
    Add Page References  11
    Go To  ${HOME_URL}
    Get Element Count  .references > li  ==  10
    Get Text  .references li:nth-child(1) .citekey  ==  Page1
    Get Text  .references li:nth-child(10) .citekey  ==  Page10
    Click  a >> text=Next
    Get Url  *=  page=2
    Get Element Count  .references > li  ==  1
    Get Text  .references li:nth-child(1) .citekey  ==  Page11
    Click  a >> text=Previous
    Get Url  *=  page=1
    Get Element Count  .references > li  ==  10
    Get Text  .references li:nth-child(1) .citekey  ==  Page1

Twenty-one references create a third page
    Add Page References  21
    Go To  ${HOME_URL}
    Get Element Count  .references > li  ==  10
    Click  a >> text=Next
    Get Url  *=  page=2
    Get Element Count  .references > li  ==  10
    Get Text  .references li:nth-child(1) .citekey  ==  Page11
    Get Text  .references li:nth-child(10) .citekey  ==  Page20
    Click  a >> text=Next
    Get Url  *=  page=3
    Get Element Count  .references > li  ==  1
    Get Text  .references li:nth-child(1) .citekey  ==  Page21
    Get Element Count  a >> text=Next  ==  0

Thirty-one references create a fourth page
    Add Page References  31
    Go To  ${HOME_URL}
    Click  a >> text=Next
    Click  a >> text=Next
    Click  a >> text=Next
    Get Url  *=  page=4
    Get Element Count  .references > li  ==  1
    Get Text  .references li:nth-child(1) .citekey  ==  Page31
    Get Element Count  a >> text=Next  ==  0

*** Keywords ***
Add Page References
    [Arguments]  ${count}
    ${end}=  Evaluate  ${count} + 1
    FOR  ${index}  IN RANGE  1  ${end}
        Add Reference  Page${index}  Page Title ${index}  Page Author ${index}  2020  Publisher
    END
