*** Settings ***
Documentation    DOIs under 10.5555/ are answered by the test stub (src/fake_dois.py),
...              so these tests never call doi.org.
Resource  resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset References

*** Test Cases ***
Add reference page has a DOI import field
    Go To  ${HOME_URL}/add_reference
    Get Element Count  input[name="doi"]  ==  1
    Get Element Count  button >> text=Fetch  ==  1

Importing an article DOI pre-fills the article form
    Import DOI  10.5555/robot-article
    Get Property  [name="entry_type"]  value  ==  article
    Get Property  [name="citekey"]  value  ==  Tester2020
    Get Property  [name="author"]  value  ==  Tester, Tina and Checker, Carl
    Get Property  [name="title"]  value  ==  Testing Bibliographies with Robots
    Get Property  [name="year"]  value  ==  2020
    Get Property  [name="journal"]  value  ==  Journal of Software Testing
    Get Property  [name="volume"]  value  ==  12
    Get Property  [name="pages"]  value  ==  34-56

Importing a book DOI pre-fills the book form
    Import DOI  https://doi.org/10.5555/robot-book
    Get Property  [name="entry_type"]  value  ==  book
    Get Property  [name="citekey"]  value  ==  Bookman2019
    Get Property  [name="publisher"]  value  ==  Stub Press
    Get Element Count  input[name="journal"]  ==  0

Imported reference is saved and listed
    Import DOI  10.5555/robot-article
    Click  button >> text=Save
    Get Url  ==  ${HOME_URL}/
    Get Text  body  *=  Testing Bibliographies with Robots
    Get Text  body  *=  Tester2020

Imported fields can be edited before saving
    Import DOI  10.5555/robot-article
    Fill Text  [name="title"]  My Corrected Title
    Click  button >> text=Save
    Get Text  body  *=  My Corrected Title
    Get Text  body  not contains  Testing Bibliographies with Robots

Importing the same DOI twice gives a unique citekey
    Import DOI  10.5555/robot-article
    Click  button >> text=Save
    Import DOI  10.5555/robot-article
    Get Property  [name="citekey"]  value  ==  Tester2020a
    Click  button >> text=Save
    Get Text  body  *=  Tester2020a

Unknown DOI shows an error
    Import DOI  10.5555/does-not-exist
    Get Text  .errors  *=  DOI not found
    Get Property  [name="doi"]  value  ==  10.5555/does-not-exist

Invalid DOI shows an error
    Import DOI  not a doi
    Get Text  .errors  *=  does not look like a DOI

*** Keywords ***
Import DOI
    [Arguments]  ${doi}
    Go To  ${HOME_URL}/add_reference
    Fill Text  [name="doi"]  ${doi}
    Click  button >> text=Fetch
