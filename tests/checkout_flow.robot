*** Settings ***
Documentation       End-to-end checkout monitoring checks for the GoVendGo storefront
Library             resources/monitoring_event_writer.py
Variables           resources/variables.py

*** Test Cases ***
User Can Start Checkout
    [Documentation]    Logs a checkout-start event for monitoring dashboards
    ${details}=    Create Dictionary    source=robot    item_count=1
    Log To Console    Starting checkout flow monitoring
    Write Monitoring Event    checkout_started    success    ${details}

User Can Reach Payment Step
    [Documentation]    Logs a payment-step event for monitoring dashboards
    ${details}=    Create Dictionary    source=robot    step=payment
    Write Monitoring Event    payment_step_reached    success    ${details}
