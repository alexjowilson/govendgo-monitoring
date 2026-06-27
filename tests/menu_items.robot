*** Settings ***
Documentation       Menu Items Check — validates live menu data in Supabase
Library             resources/supabase_keywords.py
Variables           resources/variables.py

*** Test Cases ***

Menu Has Minimum Items
    [Documentation]    Fail if fewer than MIN_MENU_ITEMS are available
    ${result}=    Menu Should Have Minimum Items    ${MIN_MENU_ITEMS}
    Log    ${result}

Menu Items Have Valid Prices
    [Documentation]    Fail if any item has a price at or below MIN_ITEM_PRICE (catches test data)
    ${result}=    Menu Items Should Have Valid Prices    ${MIN_ITEM_PRICE}
    Log    ${result}

Menu Items Are Fetchable
    [Documentation]    Confirm the menu endpoint returns a non-empty list
    ${items}=    Get Menu Items
    Should Not Be Empty    ${items}    msg=Menu items list should not be empty
    Log    Fetched ${items.__len__()} menu items
