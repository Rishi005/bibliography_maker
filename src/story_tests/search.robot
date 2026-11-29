*** Settings ***
Resource  resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset References

*** Test Cases ***
Search finds references by author
    Add Reference  SearchTest01  Book Title  Donald Knuth  1984  AW
    Go To  ${HOME_URL}
    Fill Text  [name="search"]  Knuth
    Click  button >> text=Search
    Get Url  *=  search=Knuth
    Get Text  body  *=  SearchTest01

Filter limits results to a specific entry type
    Add Reference  FilterTestBook  Book Title  Author One  2001  Pub
    Add Article  FilterTestArticle  Article Title  Author Two  2002  Journal  1  1-10
    Go To  ${HOME_URL}
    Select Options By  select[name="entry_type"]  value  book
    Click  button >> text=Search
    Get Element Count  li  ==  1
    Get Text  body  *=  FilterTestBook
    ${body}=  Get Text  body
    Should Not Contain  ${body}  FilterTestArticle