"""Create a claim-ready health-record PDF (not an insurance claim)."""
from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage
from reportlab.lib.units import mm
from pathlib import Path
from PIL import Image as PILImage
from . import db
DISCLAIMER=("This is a health record, not a claim. A vet's certificate, a post-mortem if required, "
            "and the physical ear tag are still needed. Check your insurer's policy wording for deadlines.")

def build_claim_pdf(animal_id: str) -> bytes:
    animal=db.get_animal(animal_id)
    if not animal: raise ValueError('Animal not found')
    owner=db.get_user(animal['owner_user_id'])
    village=next((v for v in db.list_villages() if v['village_id']==animal['village_id']),{})
    events=db.list_events(animal_id)
    with db.connect() as c:
        reminders=[dict(r) for r in c.execute("SELECT * FROM reminders WHERE animal_id=? AND status!='done' ORDER BY due_at",(animal_id,)).fetchall()]
    out=BytesIO(); doc=SimpleDocTemplate(out,pagesize=A4,rightMargin=16*mm,leftMargin=16*mm,topMargin=14*mm,bottomMargin=14*mm)
    styles=getSampleStyleSheet(); story=[Paragraph('JeevSanket — Animal Health Record',styles['Title']),Spacer(1,8)]
    info=[[f"Animal ID: {animal['animal_id']} ({animal['id_type']})",f"Owner: {owner['name'] if owner else 'Unknown'}"],[f"Village: {village.get('name','Unknown')} (simulated)",f"Species: {animal['species']}"],[f"Animal name: {animal.get('nickname') or 'Not recorded'}",f"Generated: {db.now()}"]]
    t=Table(info,colWidths=[85*mm,85*mm]); t.setStyle(TableStyle([('GRID',(0,0),(-1,-1),0.4,colors.grey),('PADDING',(0,0),(-1,-1),6)])); story += [t,Spacer(1,12),Paragraph('Event timeline',styles['Heading2'])]
    rows=[['Date (UTC)','Event','Details']]
    for e in events: rows.append([e['created_at'],e['type'],e.get('detail') or ''])
    if len(rows)==1: rows.append(['—','No events recorded',''])
    et=Table(rows,colWidths=[42*mm,35*mm,93*mm],repeatRows=1); et.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e8eef8')),('GRID',(0,0),(-1,-1),0.4,colors.grey),('VALIGN',(0,0),(-1,-1),'TOP'),('PADDING',(0,0),(-1,-1),5)])); story += [et,Spacer(1,12),Paragraph('Photo records',styles['Heading2'])]
    photo_count=0
    for e in events:
        p=e.get('photo_path')
        if p and Path(p).is_file():
            try:
                image_data = Path(p).read_bytes()

                # Validate the image before ReportLab attempts to render it.
                with PILImage.open(BytesIO(image_data)) as uploaded_image:
                    uploaded_image.verify()

                story.append(
                    RLImage(
                        BytesIO(image_data),
                        width=38*mm,
                        height=28*mm,
                        kind='proportional'
                    )
                )
                photo_count += 1
            except Exception:
                # Skip old or corrupted attachments without breaking the PDF.
                continue
    if photo_count==0: story.append(Paragraph('No photo attachments recorded.',styles['BodyText']))
    story += [Spacer(1,10),Paragraph('Open reminders',styles['Heading2'])]
    rr=[['Kind','Due (UTC)','Status']]+[[r['kind'],r['due_at'],r['status']] for r in reminders]
    if len(rr)==1: rr.append(['None','—','—'])
    rt=Table(rr,colWidths=[45*mm,80*mm,45*mm]); rt.setStyle(TableStyle([('GRID',(0,0),(-1,-1),0.4,colors.grey),('PADDING',(0,0),(-1,-1),5)])); story += [rt,Spacer(1,14)]
    warning=Table([[Paragraph(DISCLAIMER,styles['BodyText'])]],colWidths=[170*mm]); warning.setStyle(TableStyle([('BOX',(0,0),(-1,-1),1.2,colors.black),('BACKGROUND',(0,0),(-1,-1),colors.whitesmoke),('PADDING',(0,0),(-1,-1),9)])); story.append(warning)
    doc.build(story); return out.getvalue()
