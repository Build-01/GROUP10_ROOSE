# ROOSE Hotel Reservation System

Group 10's C# Windows Forms project for managing hotel rooms, guests, reservations, accommodation charges, and arrivals/departures.

## Current release

The application implements the planned front-desk workflow in incremental phases:

- Staff first-run setup and sign-in with salted password hashes.
- Dashboard with room availability, occupancy, arrivals/departures, in-house stays, upcoming bookings, and rooms needing attention; values reload from SQLite on entry or refresh.
- 30 seeded rooms across four development-assumption categories.
- Room management, guest registration/search/edit, and date-based availability.
- Reservation create, search, edit, cancellation, and overlap protection.
- Accommodation charge summaries with print preview.
- Check-in/check-out timestamps and room occupancy derived from checked-in reservations.

The initial release excludes public booking, card payments, POS, housekeeping, payroll, and multi-branch management. The application seed includes three Family Suite rooms (rooms ending in 10), capacity four, at ₦220,000/night. The supplied project overview names only the other three categories and does not approve this fourth rate; treat it as a configured development assumption.

## Architecture

```text
RooseHotel.App (Windows Forms)
       ├── RooseHotel.Core (models and business rules)
       └── RooseHotel.Data (SQLite repository)
                  └── RooseHotel.Core
```

The app stores its local database at `%LOCALAPPDATA%\RooseHotel\roosehotel.db`.

The UI uses white backgrounds, fine gold borders, and coffee-brown active states; see [docs/visual-style.md](docs/visual-style.md).

## Build and run

Requirements: Windows, .NET 9 SDK, and access to NuGet for the `Microsoft.Data.Sqlite` package.

```powershell
dotnet restore RooseHotel.sln
dotnet run --project RooseHotel.App
dotnet test RooseHotel.sln
```

## Download for Windows

[Download the self-contained Windows x64 app ZIP](output/download/ROOSE_Hotel_Reservation_System_Windows_x64.zip). Extract the ZIP and run `RooseHotel.App.exe`; no separate .NET runtime installation is required. The package contains the .NET 9 runtime. On first launch, create the initial staff account; no default credentials are provided. Each PC stores its own database at `%LOCALAPPDATA%\RooseHotel\roosehotel.db`.

## Seed-data assumptions to confirm

The code configures the fourth category as Family Suite at ₦220,000/night, capacity four, with rooms ending in 10. The supplied overview does not specify or approve this category or rate, so the team should retain it as an assumption until instructor/group confirmation.

## Verification and hand-in

The incremental development log and test execution evidence are in `docs/development-plan.md` and `docs/test-plan.md`. The final report PDF is in `output/pdf/`. The report includes the supplied member details, repository link, video-folder link, and screenshot evidence. The team reports the walkthrough complete. Upload the actual video and confirm folder permissions before submission. See `docs/user-guide.md` for staff workflows.
