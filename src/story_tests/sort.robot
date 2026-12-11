*** Settings ***
Resource  resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset References

*** Test Cases ***
References can be sorted oldest first
    Add Sorting References
    Go To  ${HOME_URL}
    Select Options By  select[name="sort_by"]  value  added_asc
    Click  button >> text=Search
    Get Text  .references li:nth-child(1) .citekey  ==  SortGamma
    Get Text  .references li:nth-child(2) .citekey  ==  SortAlpha
    Get Text  .references li:nth-child(3) .citekey  ==  SortBeta

References are oldest first by default
    Add Sorting References
    Go To  ${HOME_URL}
    Get Text  .references li:nth-child(1) .citekey  ==  SortGamma
    Get Text  .references li:nth-child(2) .citekey  ==  SortAlpha
    Get Text  .references li:nth-child(3) .citekey  ==  SortBeta

References can be sorted newest first
    Add Sorting References
    Go To  ${HOME_URL}
    Select Options By  select[name="sort_by"]  value  added_desc
    Click  button >> text=Search
    Get Text  .references li:nth-child(1) .citekey  ==  SortBeta
    Get Text  .references li:nth-child(2) .citekey  ==  SortAlpha
    Get Text  .references li:nth-child(3) .citekey  ==  SortGamma

References can be sorted by author A to Z
    Add Sorting References
    Go To  ${HOME_URL}
    Select Options By  select[name="sort_by"]  value  author_asc
    Click  button >> text=Search
    Get Text  .references li:nth-child(1) .citekey  ==  SortAlpha
    Get Text  .references li:nth-child(2) .citekey  ==  SortBeta
    Get Text  .references li:nth-child(3) .citekey  ==  SortGamma

References can be sorted by author Z to A
    Add Sorting References
    Go To  ${HOME_URL}
    Select Options By  select[name="sort_by"]  value  author_desc
    Click  button >> text=Search
    Get Text  .references li:nth-child(1) .citekey  ==  SortGamma
    Get Text  .references li:nth-child(2) .citekey  ==  SortBeta
    Get Text  .references li:nth-child(3) .citekey  ==  SortAlpha

Sorting preserves the active search and entry type filters
    Add Reference  SortFilterAlice  Title Searchable  Alice Author  2020  Publisher
    Add Reference  SortFilterBob  Title Searchable  Bob Author  2021  Publisher
    Add Reference  SortFilterOther  Unrelated Title  Aaron Author  2022  Publisher
    Add Article  SortFilterArticle  Article Searchable  Zelda Author  2023  Journal  1  1-10
    Go To  ${HOME_URL}
    Fill Text  [name="search"]  Searchable
    Select Options By  select[name="entry_type"]  value  book
    Select Options By  select[name="sort_by"]  value  author_asc
    Click  button >> text=Search
    Get Element Count  .references > li  ==  2
    Get Text  .references li:nth-child(1) .citekey  ==  SortFilterAlice
    Get Text  .references li:nth-child(2) .citekey  ==  SortFilterBob
    Get Text  body  *=  Searchable
    ${body}=  Get Text  body
    Should Not Contain  ${body}  SortFilterOther
    Should Not Contain  ${body}  SortFilterArticle
    Get Property  [name="search"]  value  ==  Searchable
    Get Property  select[name="entry_type"]  value  ==  book
    Get Property  select[name="sort_by"]  value  ==  author_asc

*** Keywords ***
Add Sorting References
    Add Reference  SortGamma  Gamma Title  Charlie Author  2023  Publisher
    Add Reference  SortAlpha  Alpha Title  Alice Author  2021  Publisher
    Add Reference  SortBeta  Beta Title  Bob Author  2022  Publisher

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
