*** Settings ***
Documentation       GPS Health Check — verifies the LILYGO is posting pings on schedule
Library             Collections
Library             resources/supabase_keywords.py
Variables           resources/variables.py

*** Test Cases ***

GPS Ping Is Recent
    [Documentation]    Fail if the last GPS ping is older than GPS_STALE_THRESHOLD_MINUTES
    ${result}=    Gps Ping Should Be Recent    ${GPS_STALE_THRESHOLD_MINUTES}
    Log    ${result}

GPS Record Has Required Fields
    [Documentation]    Confirm the latest ping has lat, lng, and recorded_at
    ${ping}=    Get Latest Gps Ping
    Dictionary Should Contain Key    ${ping}    latitude
    Dictionary Should Contain Key    ${ping}    longitude
    Dictionary Should Contain Key    ${ping}    recorded_at
    Log    Last ping: lat=${ping}[latitude], lng=${ping}[longitude], at=${ping}[recorded_at]
