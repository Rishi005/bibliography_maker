*** Settings ***
Resource  resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset References

*** Test Cases ***
Search finds references by author
    Add Reference  SearchTest01  Book Title  Donald Knuth  1984  AW
    Add Reference  SearchTest02  Book Title  Author Two  2001  Pub
    Go To  ${HOME_URL}
    Fill Text  [name="search"]  Knuth
    Click  button >> text=Search
    Get Url  *=  search=Knuth
    Get Text  body  *=  SearchTest01
    ${body}=  Get Text  body
    Should Not Contain  ${body}  SearchTest02

Search finds references by first name and part of the title
    Add Reference  SearchTest01  The Art of Programming  Donald Knuth  1984  AW
    Add Reference  SearchTest02  Book Title  Author Two  2001  Pub
    Go To  ${HOME_URL}
    Fill Text  [name="search"]  Donald
    Click  button >> text=Search
    Get Text  body  *=  SearchTest01
    ${body}=  Get Text  body
    Should Not Contain  ${body}  SearchTest02
    Fill Text  [name="search"]  Art of
    Click  button >> text=Search
    Get Text  body  *=  SearchTest01
    ${body}=  Get Text  body
    Should Not Contain  ${body}  SearchTest02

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

*** Keywords ***
Add Article
    [Arguments]  ${citekey}  ${title}  ${author}  ${year}  ${journal}  ${volume}  ${pages}
    Go To  ${HOME_URL}/add_reference?entry_type=article
    Fill Text  [name="citekey"]  ${citekey}
    Fill Text  [name="author"]  ${author}
    Fill Text  [name="title"]  ${title}
    Fill Text  [name="year"]  ${year}
    Fill Text  [name="journal"]  ${journal}
    Fill Text  [name="volume"]  ${volume}
    Fill Text  [name="pages"]  ${pages}
    Click  button >> text=Save
