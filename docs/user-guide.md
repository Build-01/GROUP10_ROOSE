# ROOSE Hotel — Staff Quick Guide

## First use

1. For the self-contained Windows x64 ZIP package, extract the full ZIP and run `RooseHotel.App.exe`; a separate .NET runtime installation is not required. For source development, install the .NET 9 SDK.
2. On first launch, create the initial authorized staff account. Choose a private password and keep it with the staff member; no default password is shipped or printed in this guide.
3. Sign in to open the dashboard. Close the app when finished, especially on a shared workstation.

The local SQLite file is `%LOCALAPPDATA%\RooseHotel\roosehotel.db`. Treat this as local project data; it is not a shared multi-computer deployment.

## Front-desk tasks

| Task | Navigation and steps |
| --- | --- |
| Review operations | Open **Dashboard** for total/in-service/available rooms, occupancy, today's arrivals and departures, in-house stays, the next seven days of arrivals, and rooms needing attention. The saved data reloads whenever Dashboard opens; select **Refresh** to reload it while the page is open. |
| Manage rooms | Open **Rooms** to search, filter, view details, add, or edit room details and operational status. |
| Register a guest | Open **Guests**, enter the guest's name, phone, and email, then register. Search to find or edit an existing guest. |
| Check availability | Open **Availability**, enter check-in and check-out dates and guest count, then search. Check-out is the exclusive end date. |
| Create a reservation | Open **Reservations**, select a registered guest, available room, and stay dates; review the estimate and confirm. The system rechecks availability before saving. |
| Review accommodation charge | Open **Billing**, select a reservation and review its saved nightly rate, number of nights, and total. Use print preview to print/save the summary. |
| Check in/out | Open **Check-in/Check-out**, find an eligible confirmed reservation, and record arrival. At departure, select the checked-in reservation and record checkout. The room shows **Occupied** after arrival and is released after checkout. |

## Project assumptions to confirm

The application seed uses Family Suite at ₦220,000/night with capacity four (three seeded rooms). The supplied overview does not define the fourth category or rate. Treat this as the configured development value, not an approved hotel tariff, until the group or instructor confirms it.
