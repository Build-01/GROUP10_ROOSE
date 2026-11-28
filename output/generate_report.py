from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image, Flowable, KeepTogether
from reportlab.pdfbase.pdfmetrics import stringWidth
from PIL import Image as PILImage, ImageDraw

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/pdf/ROOSE_Hotel_Reservation_System_Project_Report.pdf'; OUT.parent.mkdir(parents=True,exist_ok=True)
GOLD=colors.HexColor('#B89045'); PALE=colors.HexColor('#F8F4EB'); INK=colors.HexColor('#292621'); MUTED=colors.HexColor('#69645C'); WHITE=colors.white
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='Cover',fontName='Times-Bold',fontSize=29,leading=34,textColor=INK,alignment=TA_CENTER,spaceAfter=6))
styles.add(ParagraphStyle(name='Sub',fontName='Times-Italic',fontSize=15,leading=20,textColor=GOLD,alignment=TA_CENTER))
styles.add(ParagraphStyle(name='H1x',fontName='Times-Bold',fontSize=19,leading=23,textColor=INK,spaceBefore=3,spaceAfter=8,keepWithNext=True))
styles.add(ParagraphStyle(name='H2x',fontName='Helvetica-Bold',fontSize=11,leading=14,textColor=INK,spaceBefore=7,spaceAfter=4,keepWithNext=True))
styles.add(ParagraphStyle(name='Bodyx',fontName='Helvetica',fontSize=8.7,leading=12,textColor=INK,spaceAfter=5))
styles.add(ParagraphStyle(name='Smallx',fontName='Helvetica',fontSize=7,leading=9,textColor=INK))
styles.add(ParagraphStyle(name='Tinyx',fontName='Helvetica',fontSize=6.2,leading=7.6,textColor=INK))
styles.add(ParagraphStyle(name='Headx',fontName='Helvetica-Bold',fontSize=7,leading=8.5,textColor=INK))
styles.add(ParagraphStyle(name='Captionx',fontName='Helvetica',fontSize=8,leading=10,textColor=MUTED,alignment=TA_CENTER,spaceAfter=4))

def P(t,sty='Bodyx'): return Paragraph(t,styles[sty])
def tbl(rows,widths,fontsize='Smallx'):
    data=[]
    for i,row in enumerate(rows):
        data.append([P(str(v),'Headx' if i==0 else fontsize) for v in row])
    t=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#F1E8D7')),('LINEBELOW',(0,0),(-1,0),1,GOLD),('GRID',(0,0),(-1,-1),.35,colors.HexColor('#D9C8A6')),('ROWBACKGROUNDS',(0,1),(-1,-1),[WHITE,colors.HexColor('#FCFAF6')]),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)])); return t

class Diagram(Flowable):
    def __init__(self,title,boxes,edges,width=170*mm,height=75*mm): super().__init__(); self.title=title; self.boxes=boxes; self.edges=edges; self.width=width; self.height=height
    def wrap(self,aw,ah): return min(self.width,aw),self.height
    def draw(self):
        import math
        c=self.canv; W=self.width; H=self.height
        c.setStrokeColor(GOLD); c.setLineWidth(.6); c.roundRect(0,0,W,H,4,stroke=1,fill=0)
        c.setFillColor(INK); c.setFont('Helvetica-Bold',9); c.drawString(7,H-13,self.title)
        coords={k:(x*W,y*H) for k,x,y,label in self.boxes}
        nodes={}
        # Fit and wrap each label to the space between its neighboring nodes.
        for k,x,y,label in self.boxes:
            xx,yy=coords[k]
            neighbors=[abs(x-ox)*W for ok,ox,oy,_ in self.boxes if ok!=k and abs(y-oy)<.08 and abs(x-ox)>.001]
            maxw=min(44*mm,(min(neighbors)-5*mm) if neighbors else 44*mm)
            maxw=max(20*mm,maxw); textw=maxw-8*mm; lines=[]
            for part in label.split('\n'):
                words=part.split(); line=''
                for word in words:
                    candidate=(line+' '+word).strip()
                    if line and stringWidth(candidate,'Helvetica',6.7)>textw:
                        lines.append(line); line=word
                    else: line=candidate
                if line: lines.append(line)
            bw=min(maxw,max(22*mm,max(stringWidth(z,'Helvetica',6.7) for z in lines)+8*mm))
            bh=max(11*mm,len(lines)*8+8)
            nodes[k]=(xx,yy,bw,bh,lines)
        # Draw connectors first, clipped to box edges. Keep labels inside nodes only.
        for a,b,_label in self.edges:
            x1,y1,w1,h1,_=nodes[a]; x2,y2,w2,h2,_=nodes[b]
            dx=x2-x1; dy=y2-y1; length=max(1,(dx*dx+dy*dy)**.5)
            ux,uy=dx/length,dy/length
            r1=min((w1/2)/max(abs(ux),.001),(h1/2)/max(abs(uy),.001))
            r2=min((w2/2)/max(abs(ux),.001),(h2/2)/max(abs(uy),.001))
            sx,sy=x1+ux*r1,y1+uy*r1; ex,ey=x2-ux*r2,y2-uy*r2
            c.setStrokeColor(GOLD); c.setLineWidth(.8); c.line(sx,sy,ex,ey)
            ang=math.atan2(ey-sy,ex-sx); al=4
            c.line(ex,ey,ex-al*math.cos(ang-.45),ey-al*math.sin(ang-.45))
            c.line(ex,ey,ex-al*math.cos(ang+.45),ey-al*math.sin(ang+.45))
        for k,_x,_y,_label in self.boxes:
            xx,yy,bw,bh,lines=nodes[k]
            c.setFillColor(PALE if k!='actor' else WHITE); c.setStrokeColor(GOLD)
            c.roundRect(xx-bw/2,yy-bh/2,bw,bh,3,stroke=1,fill=1)
            c.setFillColor(INK); c.setFont('Helvetica',6.7)
            for i,line in enumerate(lines):
                c.drawCentredString(xx,yy+(len(lines)-1)*8/2-i*8-2.3,line)

class UMLUseCaseDiagram(Flowable):
    """A standard UML use-case view: stick actor, system boundary, use-case ellipses."""
    cases=[
        'Create Initial Staff Account', 'Sign In', 'View Operations Dashboard',
        'Manage Rooms', 'Manage Guest Records', 'Search Room Availability',
        'Create Reservation', 'View Reservation', 'Modify Reservation',
        'Cancel Reservation', 'View Accommodation Charges', 'Print Billing Summary',
        'Check In Guest', 'Check Out Guest'
    ]
    def __init__(self,width=164*mm,height=154*mm): super().__init__(); self.width=width; self.height=height
    def wrap(self,aw,ah): return min(self.width,aw),self.height
    def draw(self):
        c=self.canv; W=self.width; H=self.height
        bx=34*mm; by=7*mm; bw=W-bx-4*mm; bh=H-15*mm
        c.setStrokeColor(GOLD); c.setLineWidth(1); c.rect(bx,by,bw,bh,stroke=1,fill=0)
        c.setFillColor(INK); c.setFont('Helvetica-Bold',8); c.drawString(bx+4*mm,by+bh-5*mm,'ROOSE Hotel Reservation System')
        cx=bx+bw*.59; top=by+bh-14*mm; bottom=by+8*mm
        gap=(top-bottom)/(len(self.cases)-1); ew=93*mm; eh=7.5*mm
        centers=[]
        for i,name in enumerate(self.cases):
            cy=top-i*gap; centers.append((cx-ew/2,cy))
        # Actor-to-use-case associations are solid, unadorned UML associations.
        ax=16*mm; ay=by+bh/2
        c.setStrokeColor(INK); c.setLineWidth(.65)
        for (left,cy) in centers:
            c.line(ax+2.2*mm,ay,left,cy)
        # Single actor: reception staff. Guests do not access the staff system.
        c.setStrokeColor(INK); c.setLineWidth(1)
        heady=ay+5*mm; c.circle(ax,heady,2*mm,stroke=1,fill=0)
        c.line(ax,heady-2*mm,ax,ay-3*mm); c.line(ax-3*mm,ay+1*mm,ax+3*mm,ay+1*mm)
        c.line(ax,ay-3*mm,ax-2.5*mm,ay-7*mm); c.line(ax,ay-3*mm,ax+2.5*mm,ay-7*mm)
        c.setFillColor(INK); c.setFont('Helvetica',7); c.drawCentredString(ax,ay-11*mm,'Reception Staff')
        # Use cases are ellipses; labels remain inside the system boundary.
        for (left,cy),name in zip(centers,self.cases):
            c.setFillColor(WHITE); c.setStrokeColor(GOLD); c.setLineWidth(.8)
            c.ellipse(left,cy-eh/2,left+ew,cy+eh/2,stroke=1,fill=1)
            c.setFillColor(INK); c.setFont('Helvetica',7.2); c.drawCentredString(cx,cy-2.4,name)
        # UML include dependency: creating a booking uses availability search.
        idx_create=self.cases.index('Create Reservation'); idx_search=self.cases.index('Search Room Availability')
        x1=cx+ew/2; y1=centers[idx_create][1]
        x2=cx+ew/2; y2=centers[idx_search][1]
        route=bx+bw-3*mm
        c.saveState(); c.setStrokeColor(MUTED); c.setDash(3,2); c.setLineWidth(.7)
        c.line(x1,y1,route,y1); c.line(route,y1,route,y2); c.line(route,y2,x2,y2)
        c.restoreState()
        # Open arrowhead directed into the included use case.
        c.setStrokeColor(MUTED); c.line(x2,y2,x2+3*mm,y2+1.5*mm); c.line(x2,y2,x2+3*mm,y2-1.5*mm)
        c.setFillColor(INK); c.setFont('Helvetica-Oblique',6.2); c.drawCentredString(route-10*mm,(y1+y2)/2-2,'<<include>>')

def frame(c,d):
    c.saveState()
    if d.page>1:
        c.setStrokeColor(GOLD); c.setLineWidth(.6); c.line(18*mm,A4[1]-15*mm,A4[0]-18*mm,A4[1]-15*mm)
        c.setFillColor(INK); c.setFont('Helvetica-Bold',7.5); c.drawString(18*mm,A4[1]-12.5*mm,'ROOSE HOTEL  |  GROUP 10')
        c.setFillColor(MUTED); c.setFont('Helvetica',7); c.drawRightString(A4[0]-18*mm,12*mm,f'Project Report  •  {d.page}')
    c.restoreState()

doc=SimpleDocTemplate(str(OUT),pagesize=A4,leftMargin=18*mm,rightMargin=18*mm,topMargin=21*mm,bottomMargin=18*mm,title='ROOSE Hotel Reservation System - Software Engineering Project Report',author='Group 10')
st=[]
logo=ROOT/'assets/roose-brand-mark.png'
st += [Spacer(1,15*mm)]
if logo.exists(): st += [Image(str(logo),width=30*mm,height=30*mm,hAlign='CENTER'),Spacer(1,7*mm)]
st += [P('ROOSE HOTEL','Cover'),P('Hotel Room Reservation System','Sub'),Spacer(1,5*mm),P('SOFTWARE ENGINEERING PROJECT REPORT','H2x'),Spacer(1,4*mm)]
st += [tbl([['PROJECT','DEVELOPMENT APPROACH'],['Project 10 – Group 10','Incremental Development Model']],[75*mm,89*mm]),Spacer(1,9*mm),P('Project team','H2x')]
st += [tbl([['Member','Lifecycle role','Matriculation no.'],['Ruth Ben-Osagie','C# Developer and System Modeller','25120111017'],['Julius-Imoisi Obehi','Project Manager and Requirements Analyst','25120111025'],['Evbuomwan Osasogie (Osaso)','QA Tester','25120111023']],[54*mm,73*mm,37*mm]),Spacer(1,7*mm)]
st += [P('Repository: <link href="https://github.com/Build-01/GROUP10_ROOSE" color="#8E692E">github.com/Build-01/GROUP10_ROOSE</link>','Bodyx'),P('Video folder: <link href="https://drive.google.com/drive/folders/1lYzEfG-n8gAoToQhR6ziceIGje2XGpfx?usp=drive_link" color="#8E692E">https://drive.google.com/drive/folders/1lYzEfG-n8gAoToQhR6ziceIGje2XGpfx?usp=drive_link</link>','Bodyx'),Spacer(1,7*mm),P('Luxury. Comfort. Excellence.','Sub'),PageBreak()]

st += [P('1. Project Overview and Feasibility','H1x'),P('ROOSE Hotel Room Reservation System is a Windows desktop application for authorized hotel staff. It supports room and guest records, date-based availability, reservations, accommodation charge summaries, and check-in/check-out. Application records are stored in a local SQLite database.'),P('Project scope','H2x'),tbl([['Objective','System outcome'],['Manage room inventory','Maintain 30 rooms with category, capacity, nightly rate, and operating status.'],['Support reservations','Register and find guests; search room availability; create, edit, and cancel reservations.'],['Protect booking integrity','Validate date ranges and reject overlapping stays for a room.'],['Complete the stay','Calculate accommodation charges and record check-in/check-out.']],[42*mm,122*mm]),P('The current release targets one Windows workstation. Public online booking, guest accounts, online payment, restaurant/POS, housekeeping, payroll, multiple branches, and loyalty features are outside the first-release scope.'),P('Feasibility assessment','H2x'),tbl([['Area','Assessment'],['Technical','Feasible for the project scope with C# Windows Forms, .NET 9, SQLite, and a layered application structure. Automated repository and business-rule tests provide core verification.'],['Operational','The labeled staff screens follow front-desk tasks. A local database avoids a separate server. Staff need access to the workstation and routine database backups.'],['Schedule','The supplied 48-hour plan was split into planning and feature increments. The core reservation lifecycle is implemented; release acceptance evidence is documented separately.']],[28*mm,136*mm]),P('Risk management summary','H2x'),tbl([['Risk','Response'],['Overlapping bookings','Check dates before search and repeat the conflict check in the save transaction.'],['Data loss or inconsistency','Persist records in SQLite, apply constraints, and test reopening the database.'],['Scope or schedule pressure','Deliver the front-desk lifecycle in increments; defer out-of-scope modules.'],['Unconfirmed room setup','The seed configures Family Suite at ₦220,000/night for four guests. The supplied overview does not specify or approve this fourth category/rate; confirm against the group’s final inventory.']],[40*mm,124*mm]),PageBreak()]

st += [P('2. Software Requirements Specification','H1x'),P('The following requirements define the current release. They are expressed as testable system behavior and are linked to the scenarios below.'),P('Functional requirements','H2x')]
fr=[['ID','Validated requirement'],['FR-01','Authorized staff can sign in; first run supports setup of an initial staff account. Invalid credentials are rejected. Password verifiers are salted and hashed.'],['FR-02','Dashboard shows operational summaries derived from saved room and reservation records and refreshes after changes.'],['FR-03','Staff can view, search, add, and edit rooms, including number, category, nightly rate, capacity, and operational status.'],['FR-04','Staff can register guests, search by name/phone/email, and update guest contact details.'],['FR-05','Staff can search available rooms for a check-in/check-out date range. Maintenance rooms and rooms with conflicting active stays are excluded.'],['FR-06','Staff can create a confirmed reservation for a registered guest and eligible room.'],['FR-07','Check-out must follow check-in; an overlapping active reservation for the same room is rejected.'],['FR-08','Staff can find, update, and cancel reservations; cancellation releases the dates.'],['FR-09','Accommodation charges equal saved nightly rate multiplied by occupied nights.'],['FR-10','Staff can check in/out an eligible active reservation; timestamps and room occupancy reflect the action.'],['FR-11','Rooms, guests, and reservations persist when the application is closed and reopened.']]
st += [tbl(fr,[17*mm,147*mm],'Tinyx'),P('Non-functional requirements','H2x')]
nfr=[['ID','Requirement and check'],['NFR-01 Usability','Use clearly named staff screens, forms, tables, and actions for common front-desk work.'],['NFR-02 Reliability','Reject invalid input and booking conflicts without changing saved records.'],['NFR-03 Integrity','Maintain valid guest/room references and reservation status/date rules in storage.'],['NFR-04 Persistence','Store data locally in SQLite and retain it across application restarts.'],['NFR-05 Maintainability','Separate Windows Forms presentation, Core rules/models, and Data access.'],['NFR-06 Compatibility','Target Windows desktop computers with the agreed .NET runtime.']]
st += [tbl(nfr,[35*mm,129*mm]),P('Key scenarios','H2x'),P('<b>SC-01 Find and reserve:</b> Staff enters stay dates; the system validates them, lists rooms without conflicts, then checks availability again when saving the selected guest and room.'),P('<b>SC-02 Adjacent stays:</b> A stay ending on a date and a new stay beginning that date do not overlap; checkout day is not an occupied night.'),P('<b>SC-03 Cancel:</b> A cancelled confirmed reservation no longer blocks its former dates.'),P('<b>SC-04 Check in:</b> Staff can check in only a confirmed reservation active on the current date; room occupancy is updated.'),PageBreak()]

st += [P('3. Incremental Development Lifecycle','H1x'),P('The team selected the Incremental Development Model. Each increment takes requirements through design, implementation, verification, and review before work proceeds to the next feature area. The records below summarize scope and available completion evidence.'),tbl([['Increment','Scope and evidence'],['0. Planning baseline','Scope, SRS, architecture, UML models, roles, schedule, and risks documented.'],['1. Foundation','Solution, local database initialization, first staff setup/sign-in, and dashboard.'],['2. Room management','30-room seed, room details, add/edit/search/filter; repository tests passed.'],['3. Guest management','Guest registration, search, and contact editing; build and automated tests passed.'],['4. Reservations','Availability, create/edit/cancel, date validation, and conflict checks; automated tests passed.'],['5. Accommodation billing','Night count, saved room rate, total, and print summary; automated calculation test passed.'],['6. Check-in/out','Eligibility, arrival/departure timestamps, occupancy, and availability integration; lifecycle tests passed.'],['7. Release evidence','Report, screenshots, repository, test log, and demonstration link collected. Team reports the group acceptance walkthrough and sign-off complete.'],['8. Dashboard refinement','Persisted room and reservation operational metrics plus refresh; automated test passed.']],[38*mm,126*mm]),P('Team roles','H2x'),tbl([['Member','Role'],['Ruth Ben-Osagie','C# Developer; System Modeller'],['Julius-Imoisi Obehi','Project Manager; Requirements Analyst'],['Evbuomwan Osasogie (Osaso)','QA Tester']],[70*mm,94*mm]),P('Version control','H2x'),P('The source repository and its commit history are available at <link href="https://github.com/Build-01/GROUP10_ROOSE" color="#8E692E">the Group 10 GitHub repository</link>. Contributions should be attributed to the actual contributor recorded by Git.'),PageBreak()]

st += [P('4. System and Design Diagrams','H1x'),P('The diagrams use standard UML notation for the use-case model and show the implemented architecture and reservation workflow.'),P('System architecture','H2x'),Diagram('Three-layer application and local persistence',[('staff',.09,.48,'Reception\nstaff'),('ui',.29,.48,'Windows Forms\nRooseHotel.App'),('core',.51,.48,'Core models\nand rules'),('data',.72,.48,'Data repository\nADO.NET'),('db',.91,.48,'SQLite\nlocal database')],[('staff','ui',''),('ui','core',''),('ui','data',''),('data','db','')],height=58*mm),PageBreak()]

st += [P('4.1 UML Use-Case Diagram','H1x'),P('Reception Staff is the only system actor in this release. Guests are managed as records by staff and do not sign in. The dashed include relationship shows that creating a reservation uses the room-availability search.'),UMLUseCaseDiagram(),PageBreak()]

st += [P('Class diagram','H2x'),Diagram('Core entities and relationships',[('guest',.18,.66,'Guest\nId, name, phone, email'),('res',.49,.66,'Reservation\nGuestId, RoomId, dates, status'),('room',.81,.66,'Room\nnumber, category, rate, capacity'),('staff',.18,.25,'StaffAccount\nusername, salt, hash'),('rules',.49,.25,'ReservationRules\ndates, overlap, charge'),('summary',.81,.25,'DashboardSummary\nrooms, occupancy, arrivals')],[('guest','res','1 to many'),('room','res','1 to many'),('res','rules','validated by'),('room','summary','aggregated'),('res','summary','aggregated')],height=81*mm),P('Sequence diagram: room booking','H2x'),Diagram('Availability search and safe reservation save',[('staff',.10,.72,'Staff'),('ui',.31,.72,'Windows Forms'),('rules',.52,.72,'Core rules'),('repo',.72,.72,'Repository'),('db',.91,.72,'SQLite'),('request',.31,.25,'Enter dates\nand guest'),('check',.58,.25,'Validate / recheck\nroom overlap'),('save',.84,.25,'Save or reject\nreservation')],[('staff','ui',''),('ui','rules','validate'),('ui','repo','search'),('repo','db','read'),('staff','request','select'),('repo','check','transaction'),('check','save','valid?')],height=78*mm),PageBreak()]

st += [P('Activity diagram: reservation','H2x'),Diagram('Booking decision flow',[('start',.10,.78,'Start'),('dates',.32,.78,'Enter stay\ndates'),('valid',.55,.78,'Dates valid?'),('search',.78,.78,'Search available\nrooms'),('select',.78,.43,'Select guest\nand room'),('conflict',.54,.43,'Still available\nat save?'),('persist',.31,.43,'Save confirmed\nreservation'),('charge',.31,.16,'Calculate nights\nand charge'),('reject',.88,.16,'Reject / refresh\nsearch')],[('start','dates',''),('dates','valid',''),('valid','search','yes'),('valid','reject','no'),('search','select','found'),('select','conflict',''),('conflict','persist','yes'),('conflict','reject','no'),('persist','charge','')],height=83*mm),P('Data design','H2x'),P('Rooms stores identity, category, rate, capacity, and operational status. Guests stores contact details. Reservations links one guest and one room, with ISO-format booked dates, status, and nullable actual arrival/departure timestamps. Staff stores a unique username and password salt/hash. SQLite foreign keys and uniqueness constraints protect record relationships. Room occupancy is derived from an active checked-in reservation.'),P('The overlap rule is <b>existing.CheckIn &lt; requested.CheckOut AND requested.CheckIn &lt; existing.CheckOut</b>. This permits adjacent stays. DashboardSummary is rebuilt from persisted records when the dashboard opens or refreshes.'),PageBreak()]

st += [P('5. Testing and Validation Log','H1x'),P('Testing used unit tests for booking rules, integration tests against SQLite, a Release build, screenshots, and the team-reported acceptance walkthrough. Team-reported manual results are labeled accordingly.'),P('Test plan','H2x'),tbl([['Level','Purpose','Evidence'],['Unit','Date boundaries, overlap, password, and charge rules.','Automated xUnit tests.'],['Integration','Repository CRUD, constraints, migration, lifecycle, and persistence.','Automated SQLite-backed xUnit tests.'],['System','Complete workflow through Windows Forms.','Team reports a completed walkthrough; detailed results are listed in the test cases.'],['Acceptance','Confirm behavior against team scenarios.','Team reports group walkthrough and sign-off complete.']],[25*mm,72*mm,67*mm]),P('Representative test cases','H2x')]
tests=[['ID / level','Input or action','Expected output','Actual output','Result'],['UT-01 Unit','Valid, empty, reversed, adjacent, overlapping dates','Invalid range rejected; adjacent allowed; overlap detected','Date boundary and overlap tests passed','Pass'],['UT-02 Unit','₦120,000 rate × 3 nights','₦360,000 charge','₦360,000 returned','Pass'],['IT-01 Integration','Initialize empty SQLite database twice','30 rooms and 4 categories created once','Seed/idempotency test passed','Pass'],['IT-02 Integration','Create two overlapping reservations for same room','Conflicting booking rejected','Overlap test passed','Pass'],['IT-03 Integration','Cancel confirmed booking then search dates','Cancelled stay no longer blocks room','Lifecycle test passed','Pass'],['IT-04 Integration','Save guest and reservation, reopen repository','Records remain available','Persistence-after-reopen test passed','Pass'],['IT-05 Integration','Create/update room; attempt duplicate room number','Updates persist; duplicate rejected','Room and constraint tests passed','Pass'],['IT-06 Integration','Create, update, search guest details','Saved details returned by search','Guest repository tests passed','Pass'],['IT-07 Integration','Check in then check out an active reservation','Timestamps saved; room occupied then released','Lifecycle/migration test passed','Pass'],['IT-08 Integration','Reopen records and build dashboard summary','Counts reflect saved rooms, stays, and maintenance','Dashboard refresh test passed','Pass'],['ST-01 System','Staff setup/login and full guest-to-booking workflow','Screens and totals agree with saved records','Team reports successful walkthrough; dashboard screenshot supplied','Pass (team-reported)'],['ST-02 System','Register guest, create reservation, review billing','Saved guest, reservation, and charge agree','Team reports successful walkthrough; guest/reservation/billing screenshots supplied','Pass (team-reported)'],['ST-03 System','Check in and check out an eligible booking','State and room availability change in order','Team reports successful walkthrough; checked-in screenshot supplied','Pass (team-reported)'],['ST-04 System','Filter room list and open billing print preview','Only matching rooms display; preview shows saved charge','Supplied category-filter and print-preview screenshots','Pass (visual evidence)'],['AT-01 Acceptance','Group scenario walkthrough and sign-off','Group reviews and accepts the core application','Team confirms walkthrough and sign-off complete','Complete (team-reported)']]
st += [tbl(tests,[22*mm,38*mm,38*mm,43*mm,17*mm],'Tinyx'),Spacer(1,4),P('<b>Latest automated run:</b> 13 passed, 0 failed (28 Nov 2026). <b>Release build:</b> 0 warnings, 0 errors. The team reports the group walkthrough and sign-off complete. The team has viewed and approved the demonstration video; confirm the instructor can open it from the shared Drive folder before submission. Specific manual outputs are labeled team-reported or visual evidence in the test table.'),PageBreak()]

st += [P('6. Application Screenshots','H1x'),P('The following screenshots were supplied as evidence from the running Windows application. They show the principal room, guest, reservation, billing, check-in, and dashboard screens.')]
shots=[('Room Availability','135015'),('Guest Management — registration','135034'),('Guest Management — edit','135352'),('Reservation Management — create','135413'),('Billing Summary','135428'),('Check-in validation','135451'),('Billing print preview','135634'),('Checked-in reservation state','135655'),('Operations dashboard','134438'),('Room Management','134901'),('Room Management — category filter','134948')]
# each screenshot placed on a dedicated, consistently sized page for readability
for i,(caption,code) in enumerate(shots):
    if i: st.append(PageBreak())
    src=Path(r'C:\Users\bensa\Pictures\Screenshots')/f'Screenshot 2026-11-28 {code}.png'
    if not src.exists():
        src=Path('/tmp')/'missing.png'
    st += [P(f'6.{i+1} {caption}','H2x'),Spacer(1,5*mm)]
    im=PILImage.open(src).convert('RGB'); target=ROOT/'output/evidence/screenshots'; target.mkdir(parents=True,exist_ok=True)
    # Hide guest contact details in the two screenshots that expose them.
    draw=ImageDraw.Draw(im)
    if code=='135034':
        draw.rectangle((500,210,1125,236),fill='white')
    elif code=='135352':
        draw.rectangle((501,368,860,394),fill='white')
        draw.rectangle((501,438,860,464),fill='white')
    dest=target/f'{i+1:02d}-{caption.lower().replace(" ","-").replace("—","-").replace("/","-")}.jpg'
    im.thumbnail((1500,1000)); im.save(dest,'JPEG',quality=88,optimize=True)
    iw,ih=im.size; maxw=170*mm; maxh=217*mm; scale=min(maxw/iw,maxh/ih)
    st += [Image(str(dest),width=iw*scale,height=ih*scale,hAlign='CENTER'),Spacer(1,3*mm),P(caption,'Captionx')]

st += [PageBreak(),P('7. Release Notes and References','H1x'),P('The solution is organized into Windows Forms presentation, Core models and rules, and Data access with SQLite persistence. The Windows x64 ZIP is self-contained and includes the .NET 9 runtime, so teammates do not need to install the Desktop Runtime separately. Each computer stores its own SQLite database. .NET 9 support ended on 10 November 2026; retarget to supported .NET 10 before broader deployment.'),P('Project links','H2x'),P('GitHub repository: <link href="https://github.com/Build-01/GROUP10_ROOSE" color="#8E692E">https://github.com/Build-01/GROUP10_ROOSE</link>'),P('Video folder: <link href="https://drive.google.com/drive/folders/1lYzEfG-n8gAoToQhR6ziceIGje2XGpfx?usp=drive_link" color="#8E692E">https://drive.google.com/drive/folders/1lYzEfG-n8gAoToQhR6ziceIGje2XGpfx?usp=drive_link</link>'),P('Project documents','H2x'),P('Requirements and scenarios: <b>docs/requirements.md</b>. Design models: <b>docs/design.md</b>. Increment plan: <b>docs/development-plan.md</b>. Test plan and execution log: <b>docs/test-plan.md</b>. Staff instructions: <b>docs/user-guide.md</b>.'),P('Configuration note','H2x'),P('The current seed uses three Family Suite rooms, capacity four, at ₦220,000/night. The supplied project overview does not name or approve the fourth category/rate, so this remains a configured development assumption until the group or instructor confirms it.'),P('Completion status','H2x'),P('The core application has 13 passing automated tests and a clean Release build. The team reports the group walkthrough and sign-off complete and has reviewed the demonstration video. Confirm that the instructor can open the video in the shared Drive folder before submission.'),Spacer(1,10*mm),P('ROOSE HOTEL  •  PROJECT 10  •  GROUP 10','Sub')]

doc.build(st,onFirstPage=frame,onLaterPages=frame)
print(OUT)
