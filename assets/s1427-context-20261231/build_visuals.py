from pathlib import Path
from html import escape
from PIL import ImageFont
import hashlib, json, shutil

OUT=Path(__file__).parent
UPLOAD=OUT.parent/'upload'
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
INK='#122d40'; PURPLE='#62408a'; PL='#f1ebf7'; TEAL='#176b5b'; TL='#edf6f3'; RED='#9c3d47'; RL='#fbf1f2'; GOLD='#8e571b'; GL='#fff6e8'; GRAY='#526575'; SL='#f0f4f7'

def wrapped(text,width,size,bold=False):
    font=ImageFont.truetype(BOLD if bold else FONT,size)
    result=[]
    for para in text.split('\n'):
        line=''
        for word in para.split():
            trial=(line+' '+word).strip()
            if font.getlength(trial)>width and line:
                result.append(line);line=word
            else:line=trial
        result.append(line)
    return result

class SVG:
    def __init__(self,w,h,title,desc,lang):
        self.w=w;self.h=h;self.parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc" xml:lang="{lang}"><title id="title">{escape(title)}</title><desc id="desc">{escape(desc)}</desc><defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="{GOLD}"/></marker></defs><rect width="{w}" height="{h}" fill="#ffffff"/>']
    def box(self,x,y,w,h,fill=SL,stroke='#c9d4db',r=20,sw=2):
        self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
    def text(self,x,y,t,size=28,bold=False,color=INK,anchor='start'):
        self.parts.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans, Arial, sans-serif" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}" text-anchor="{anchor}">{escape(t)}</text>')
    def para(self,x,y,t,width,size=28,bold=False,color=INK,line=None,anchor='start'):
        line=line or size*1.35
        for i,s in enumerate(wrapped(t,width,size,bold)):
            self.text(x,y+i*line,s,size,bold,color,anchor)
        return y+len(wrapped(t,width,size,bold))*line
    def path(self,d,color=GRAY,dash=False,arrow=False,sw=3):
        self.parts.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}"'+(' stroke-dasharray="10 8"' if dash else '')+(' marker-end="url(#arrow)"' if arrow else '')+'/>')
    def circle(self,cx,cy,r,fill,stroke):
        self.parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" fill-opacity="0.7" stroke="{stroke}" stroke-width="3"/>')
    def save(self,name):
        (OUT/name).write_text(''.join(self.parts)+'</svg>',encoding='utf-8')

def head(s,eyebrow,title,subtitle=None):
    s.text(54,48,eyebrow,22,True,PURPLE)
    y=s.para(54,112,title,1092,48,True,line=60)
    if subtitle:s.para(54,y+10,subtitle,1092,25,color=GRAY,line=34)

def master(lang):
    es=lang=='es';s=SVG(1200,1740,'S1427/2026 · El fallo y la denuncia' if es else 'S1427/2026 · The judgment and the allegation','Esquema explicativo de la hipótesis atribuida a Gil Marer. Distingue titulares, actuaciones, intereses económicos, daños y prueba contraria.' if es else 'Explanatory diagram of Gil Marer’s allegation. It distinguishes right-holders, acts, economic interests, harm and counterevidence.',lang)
    head(s,'POR DERECHO · SUN PARK · GC-APP-004','El fallo dentro de la denuncia' if es else 'The judgment within the allegation','S1427/2026 · RPL 2523/2025 · Sección Cuarta' if es else 'S1427/2026 · RPL 2523/2025 · Section Four')
    s.box(48,200,1104,155,PL,PURPLE)
    s.text(76,238,'ALEGACIÓN DE GIL MARER' if es else 'GIL MARER’S ALLEGATION',23,True,PURPLE)
    s.para(76,282,'Prevaricación judicial y protección institucional del desplazamiento patrimonial denunciado.' if es else 'Judicial prevaricación and institutional protection of the alleged patrimonial displacement.',1046,32,True,line=43)
    s.box(48,385,1104,152,SL,'#879aa8')
    s.text(76,427,'DERECHOS Y TITULARES DISTINTOS' if es else 'DISTINCT RIGHTS AND RIGHT-HOLDERS',28,True)
    s.para(76,466,'AWESWELL LIMITED · LPB · Matkator · otros titulares\nParticipaciones, propiedad, posesión, explotación e ingresos.' if es else 'AWESWELL LIMITED · LPB · Matkator · other right-holders\nShares, ownership, possession, operation and income.',1046,27,line=38)
    s.path('M600 537 V557 M225 557 H975 M225 557 V585 M600 557 V585 M975 557 V585')
    tracks=[('JUDICIAL' if es else 'JUDICIAL','S1427/2026\nSección Cuarta\nCalificación concursal\nActos y alcance concretos' if es else 'S1427/2026\nSection Four\nInsolvency classification\nSpecific acts and scope'),('FISCAL' if es else 'PROSECUTORIAL','Dictámenes, decisiones\ny remisiones\nIdentificar autor, fecha\ny conocimiento' if es else 'Opinions, decisions\nand referrals\nIdentify author, date\nand knowledge'),('ADMINISTRATIVA' if es else 'ADMINISTRATIVE','Actividad y turismo\nIncentivos y supervisión\nIdentificar competencia\ny actuación' if es else 'Activity and tourism\nIncentives and oversight\nIdentify powers\nand action')]
    for x,(a,b) in zip([48,425,802],tracks):
        s.box(x,585,350,240,SL,'#879aa8')
        s.text(x+22,628,a,26,True)
        s.para(x+22,675,b,306,24,line=34)
    s.path('M223 825 V851 L600 882',GOLD,True,True)
    s.path('M600 825 V882',GOLD,True,True)
    s.path('M977 825 V851 L600 882',GOLD,True,True)
    s.box(48,894,1104,165,GL,GOLD)
    s.text(76,936,'HIPÓTESIS CAUSAL QUE SE INVESTIGA' if es else 'CAUSAL HYPOTHESIS TO INVESTIGATE',26,True,GOLD)
    s.para(76,977,'Actos u omisiones habrían contribuido a conservar el control y la ventaja económica discutidos. Precisar conocimiento, facultades, beneficio y efecto de cada actuación.' if es else 'Acts or omissions may have helped preserve disputed control and economic advantage. Establish knowledge, powers, benefit and effect for each act.',1044,27,line=37)
    s.path('M600 1059 V1082 M315 1082 H885 M315 1082 V1108 M885 1082 V1108',GOLD,True)
    s.box(48,1116,536,220,TL,TEAL)
    s.text(74,1157,'BANDA 2' if es else 'BAND 2',29,True,TEAL)
    s.para(74,1197,'Acosta Matos · RICPE\nHNT / MYND Yaiza\nActivos, financiación y empleo.\nEntidades y funciones distintas.' if es else 'Acosta Matos · RICPE\nHNT / MYND Yaiza\nAssets, finance and employment.\nDistinct entities and roles.',484,25,line=33)
    s.box(616,1116,536,220,RL,RED)
    s.text(642,1157,'MURO DEL DAÑO' if es else 'WALL OF HARM',29,True,RED)
    s.para(642,1197,'Efectos alegados:\nuso e ingresos perdidos, cargas y obstáculos a la tutela.\nPrecisar titular, derecho y periodo.' if es else 'Alleged effects:\nlost use and income, liabilities and obstacles to remedies.\nIdentify holder, right and period.',484,25,line=33)
    s.path('M48 1240 H20 V968 H40',GOLD,True,True,2.5)
    s.para(64,1382,'TRANVÍA: ¿la exposición económica de terceros habría dificultado la corrección?' if es else 'TROLLEY: could third-party economic exposure have discouraged corrective action?',1072,27,True,GOLD,line=38)
    s.box(48,1452,1104,125,SL,'#879aa8')
    s.text(72,1486,'CONTRASTE INDISPENSABLE · S233/2020' if es else 'ESSENTIAL COUNTEREVIDENCE · S233/2020',23,True)
    s.para(72,1520,'La Sección Quinta otorgó tutela procesal real a Matkator: nulidad desde el 6-11-2018 para resolver su intervención. No decidió la restitución patrimonial.' if es else 'Section Five granted Matkator real procedural relief: annulment from 6 November 2018 so its intervention request would be decided. It did not determine patrimonial restoration.',1056,23,line=31)
    s.path('M52 1611 H122',GRAY,False,False,3);s.text(140,1619,'Relación documental o secuencia; no prueba de causalidad.' if es else 'Documentary relation or sequence; not proof of causation.',21)
    s.path('M52 1645 H122',GOLD,True,False,3);s.text(140,1653,'Hipótesis causal: requiere prueba individual y contraste.' if es else 'Causal hypothesis: requires individual evidence and testing.',21)
    s.text(52,1690,'Fuentes: S1427/2026, pp. 1–2 y 24; S233/2020, pp. 3–4; esquemas aportados.' if es else 'Sources: S1427/2026, pp. 1–2 and 24; S233/2020, pp. 3–4; supplied diagrams.',18,color=GRAY)
    s.text(52,1718,'Banda 2: original, p. 24 + D04 (contexto económico y laboral).' if es else 'Band 2: original, p. 24 + D04 (economic and employment background).',18,color=GRAY)
    s.save(f'institutional-context-{lang}.svg')

def trolley(lang):
    es=lang=='es';s=SVG(1200,1100,'La pregunta del tranvía' if es else 'The Trolley question','Hipótesis sobre protección económica y sacrificio de derechos, con examen de alternativas legales.' if es else 'Hypothesis about economic protection and sacrifice of rights, tested against lawful alternatives.',lang)
    head(s,'POR DERECHO · MÉTODO DEL TRANVÍA' if es else 'POR DERECHO · THE TROLLEY METHOD','¿Por qué sacrificar derechos?' if es else 'Why sacrifice rights?','Hipótesis atribuida a Gil Marer · examen de decisiones concretas' if es else 'Hypothesis attributed to Gil Marer · examination of specific decisions')
    s.box(220,225,760,145,SL,'#879aa8')
    s.text(600,269,'DECISIÓN O DENEGACIÓN CONCRETA' if es else 'A SPECIFIC DECISION OR REFUSAL',28,True,anchor='middle')
    s.para(600,311,'Autor · conocimiento · facultades · momento\n¿Qué razón pública se invocó realmente?' if es else 'Actor · knowledge · powers · timing\nWhat public rationale was actually invoked?',700,26,line=37,anchor='middle')
    s.path('M600 370 V405 M315 405 H885 M315 405 V435 M885 405 V435',GOLD,True)
    s.box(48,443,536,220,TL,TEAL)
    s.text(76,489,'CONTINUIDAD ECONÓMICA' if es else 'ECONOMIC CONTINUITY',27,True,TEAL)
    s.para(76,534,'Actividad, empleo, financiación y terceros de buena fe.\nIdentificar el riesgo real y quién lo invocó.' if es else 'Activity, employment, financing and good-faith third parties.\nIdentify the actual risk and who invoked it.',480,28,line=37)
    s.box(616,443,536,220,RL,RED)
    s.text(644,489,'DERECHOS AFECTADOS' if es else 'AFFECTED RIGHTS',27,True,RED)
    s.para(644,534,'Propiedad, explotación, ingresos y tutela efectiva.\nDistinguir daño incidental de uso instrumental.' if es else 'Property, operation, income and effective remedies.\nDistinguish incidental harm from instrumental use.',480,28,line=37)
    s.path('M315 663 V704 H885 V663',GRAY)
    s.path('M600 704 V737',GRAY)
    s.box(48,745,1104,190,PL,PURPLE)
    s.text(76,790,'ALTERNATIVA LEGAL QUE PRESERVE AMBOS' if es else 'A LAWFUL ALTERNATIVE PRESERVING BOTH',29,True,PURPLE)
    s.para(76,837,'¿Qué medida lícita era viable entonces? ¿Quién podía adoptarla, con qué coste y qué respuesta?\nExaminar supervisión, gestión e ingresos protegidos.' if es else 'What lawful measure was viable then? Who could adopt it, at what cost and with what response?\nExamine oversight, management and protected income.',1048,28,line=38)
    s.para(58,987,'El empleo y la inversión no prueban por sí solos un móvil. El nexo alegado requiere prueba del uso concreto de esos intereses y de su efecto sobre los derechos.' if es else 'Employment and investment alone do not prove motive. The alleged link requires evidence of how those interests were used and their effect on rights.',1084,25,color=GRAY,line=35)
    s.text(58,1072,'Líneas discontinuas: hipótesis que se contrasta. Esquema explicativo, no decisión judicial.' if es else 'Dashed lines: hypothesis to be tested. Explanatory diagram, not a judicial finding.',20,color=GRAY)
    s.save(f'trolley-rights-{lang}.svg')

def continuity(lang):
    es=lang=='es';s=SVG(1200,1120,'Continuidad personal documentada: 2014 y 2026' if es else 'Documented personal continuity: 2014 and 2026','Comparación de dos procedimientos distintos y contraprueba procesal de 2020.' if es else 'Comparison of two distinct proceedings with procedural counterevidence from 2020.',lang)
    head(s,'POR DERECHO · ACTUACIONES IDENTIFICADAS' if es else 'POR DERECHO · IDENTIFIED PARTICIPATION','Una persona, dos procedimientos' if es else 'One person, two proceedings','Coincidencia documentada; examinar cada acto y su alcance.' if es else 'Documented overlap; examine each act and its scope.')
    s.circle(410,494,277,'#edf2f8','#6784a4');s.circle(790,494,277,'#f3edf7','#9874af')
    s.text(321,330,'S89/2014',38,True,anchor='middle');s.text(879,330,'S1427/2026',38,True,anchor='middle')
    for x,rows in [(315, ['13 enero 2014','Sección Cuarta','Posesión','18 bungalows'] if es else ['13 January 2014','Section Four','Possession','18 bungalows']),(885,['17 diciembre 2026','Sección Cuarta','Calificación','concursal'] if es else ['17 December 2026','Section Four','Insolvency','classification'])]:
        for i,t in enumerate(rows):s.text(x,386+i*43,t,29,False,anchor='middle')
    for i,t in enumerate(['SUÁREZ','RAMOS']):s.text(600,453+i*38,t,28,True,PURPLE,'middle')
    s.para(600,532,'2014: ponente\n2026: preside' if es else '2014: reporting\n2026: presiding',165,19,True,PURPLE,line=31,anchor='middle')
    s.para(315,609,'Ponente:\nSuárez Ramos' if es else 'Reporting magistrate:\nSuárez Ramos',330,26 if es else 24,True,line=36,anchor='middle')
    s.para(885,609,'Ponente:\nTomás González\nMarcos' if es else 'Reporting magistrate:\nTomás González\nMarcos',350,25,True,line=35,anchor='middle')
    s.text(600,809,'Objetos y composiciones distintos · No demuestra intención por sí solo' if es else 'Different objects and panels · The overlap alone does not establish intent',24,True,anchor='middle')
    s.box(48,852,1104,180,SL,'#879aa8')
    s.text(76,892,'S233/2020 · SECCIÓN QUINTA · MATKATOR' if es else 'S233/2020 · SECTION FIVE · MATKATOR',26,True)
    s.para(76,934,'Tutela procesal real: nulidad desde el 6-11-2018 para resolver la solicitud de intervención. La sentencia no decidió la restitución patrimonial. Debe examinarse su ejecución posterior.' if es else 'Real procedural relief: annulment from 6 November 2018 so the intervention request would be decided. The judgment did not determine patrimonial restoration. Subsequent implementation requires examination.',1048,26,line=37)
    s.para(58,1060,'Fuentes: S89/2014, pp. 1–3 y fallo; S1427/2026, pp. 1–2 y 24; S233/2020, pp. 3–4.' if es else 'Sources: S89/2014, pp. 1–3 and operative order; S1427/2026, pp. 1–2 and 24; S233/2020, pp. 3–4.',1084,21,color=GRAY,line=29)
    s.save(f'judicial-continuity-{lang}.svg')

def loop(lang):
    es=lang=='es';s=SVG(1200,1140,'Hipótesis de refuerzo institucional sucesivo' if es else 'Hypothesis of successive institutional reinforcement','Cada flecha representa una hipótesis de uso posterior de decisiones anteriores, no causalidad establecida.' if es else 'Each arrow represents a hypothesis of later reliance on earlier decisions, not established causation.',lang)
    head(s,'POR DERECHO · LA ALEGACIÓN DE BLINDAJE' if es else 'POR DERECHO · THE ALLEGED SHIELDING','Refuerzo institucional sucesivo' if es else 'Successive institutional reinforcement','¿Se utilizó una decisión de alcance limitado como respuesta a una cuestión que no resolvió?' if es else 'Was a limited decision used to answer a question it had not resolved?')
    s.box(350,245,500,130,SL,'#879aa8');s.text(600,292,'DECISIONES JUDICIALES' if es else 'JUDICIAL DECISIONS',26,True,anchor='middle');s.text(600,336,'Objeto y alcance real' if es else 'Actual object and scope',25,anchor='middle')
    s.box(884,456,270,190,SL,'#879aa8');s.text(1019,505,'FISCALÍA' if es else 'PROSECUTION',27,True,anchor='middle');s.para(1019,550,'Examen, decisión\ny remisión' if es else 'Examination,\ndecision and referral',235,25,line=36,anchor='middle')
    s.box(350,752,500,130,SL,'#879aa8');s.text(600,798,'ADMINISTRACIÓN' if es else 'ADMINISTRATION',28,True,anchor='middle');s.text(600,843,'Reconocimiento y supervisión' if es else 'Recognition and supervision',25,anchor='middle')
    s.box(46,456,270,190,SL,'#879aa8');s.para(181,502,'INTERESES\nECONÓMICOS' if es else 'ECONOMIC\nINTERESTS',238,25,True,line=34,anchor='middle');s.para(181,575,'Exposición y\nconfianza de terceros' if es else 'Third-party exposure\nand reliance',238,23,line=31,anchor='middle')
    s.box(347,439,506,225,GL,GOLD)
    s.text(600,480,'PERÍMETRO EXAMINADO' if es else 'PERIMETER UNDER REVIEW',24,True,GOLD,'middle')
    s.para(600,525,'Acosta Matos · RICPE\nHotel New Trend · MYND\nEntidades y funciones\ndiferenciadas' if es else 'Acosta Matos · RICPE\nHotel New Trend · MYND\nDistinct entities\nand roles',460,27,line=37,anchor='middle')
    s.path('M865 310 Q1020 318 1020 439',GOLD,True,True)
    s.path('M1020 663 Q1020 817 869 817',GOLD,True,True)
    s.path('M332 817 Q180 817 180 665',GOLD,True,True)
    s.path('M180 439 Q180 310 332 310',GOLD,True,True)
    s.box(48,933,1104,133,PL,PURPLE)
    s.text(76,976,'PARA CADA FLECHA' if es else 'FOR EVERY ARROW',25,True,PURPLE)
    s.para(76,1018,'Resolución anterior · qué decidió · quién la invocó después · con qué conocimiento y efecto.' if es else 'Earlier decision · what it resolved · who relied on it later · with what knowledge and effect.',1048,27,line=37)
    s.text(54,1110,'Líneas discontinuas: hipótesis que exige prueba individual. No acredita concierto ni culpa colectiva.' if es else 'Dashed lines: hypothesis requiring individual evidence. It does not establish agreement or collective guilt.',20,color=GRAY)
    s.save(f'institutional-reinforcement-{lang}.svg')

def share(lang):
    es=lang=='es';s=SVG(1200,630,'S1427/2026 · El fallo y la denuncia' if es else 'S1427/2026 · The judgment and the allegation','Vista para compartir: distingue la sentencia concursal de la denuncia de Gil Marer.' if es else 'Sharing image distinguishing the insolvency judgment from Gil Marer’s allegation.',lang)
    s.parts.append(f'<rect width="18" height="630" fill="{PURPLE}"/>')
    s.text(64,62,'POR DERECHO · SUN PARK · GC-APP-004',23,True,PURPLE)
    s.text(64,145,'S1427/2026',58,True)
    s.text(64,218,'El fallo y la denuncia' if es else 'The judgment and the allegation',49,True)
    s.box(54,260,1092,192,PL,PURPLE)
    s.text(82,302,'ALEGACIÓN DE GIL MARER' if es else 'GIL MARER’S ALLEGATION',23,True,PURPLE)
    s.para(82,349,'Prevaricación judicial y protección institucional del desplazamiento patrimonial denunciado.' if es else 'Judicial misconduct amounting to prevaricación and institutional protection of the alleged patrimonial displacement.',1032,32,True,line=43)
    s.box(54,480,1092,65,TL,TEAL)
    s.text(600,523,'Sentencia concursal · No es condena penal' if es else 'Insolvency judgment · Not a criminal conviction',30,True,TEAL,'middle')
    s.text(64,595,'Texto íntegro · pruebas en contrario · Banda 2 · Muro del Daño' if es else 'Full judgment · counterevidence · Band 2 · Wall of Harm',24,color=GRAY)
    s.save(f's1427-share-{lang}.svg')

def trolley_annex():
    s=SVG(1200,650,'El tranvía: continuidad, derechos y alternativa legal','Versión compacta para el anexo. Hipótesis atribuida a Gil Marer que exige comprobar una decisión concreta, el daño incidental o instrumental y una alternativa legal que preserve actividad y derechos.','es')
    s.text(48,38,'POR DERECHO · MÉTODO DEL TRANVÍA · VERSIÓN PARA ANEXO',20,True,PURPLE)
    s.text(48,91,'Continuidad, derechos y alternativa legal',39,True)
    s.text(48,128,'Hipótesis atribuida a Gil Marer · examen de decisiones concretas',23,color=GRAY)
    s.box(48,154,1104,100,SL,'#879aa8')
    s.text(76,192,'DECISIÓN O DENEGACIÓN CONCRETA',27,True)
    s.text(76,232,'Autor · conocimiento · facultades · momento · razón pública realmente invocada',23)
    s.path('M600 254 V275 M218 275 H600 M218 275 V293 M600 275 V293',GOLD,True)
    s.box(48,302,340,238,TL,TEAL)
    s.para(70,339,'CONTINUIDAD\nECONÓMICA',296,24,True,TEAL,line=31)
    s.para(70,409,'Actividad, empleo, financiación y terceros de buena fe. Riesgo real y quién lo invocó.',296,22,line=29)
    s.box(430,302,340,238,RL,RED)
    s.para(452,339,'DERECHOS\nAFECTADOS',296,24,True,RED,line=31)
    s.para(452,409,'Propiedad, explotación, ingresos y tutela. Distinguir daño incidental de uso instrumental.',296,22,line=29)
    s.box(812,302,340,238,PL,PURPLE)
    s.para(834,339,'ALTERNATIVA\nLEGAL',296,24,True,PURPLE,line=31)
    s.para(834,409,'Preservar ambos. Medida viable entonces: quién podía adoptarla, coste y respuesta.',296,22,line=29)
    s.path('M388 422 H418',GRAY,False,False,2)
    s.path('M770 422 H800',GRAY,False,False,2)
    s.para(48,584,'El empleo y la inversión no prueban el móvil. Comprobar el uso concreto de esos intereses y su efecto sobre los derechos.',1104,23,color=GRAY,line=31)
    s.text(48,643,'Línea discontinua: hipótesis que se contrasta. La alternativa exige comprobar competencia y viabilidad.',18,color=GRAY)
    s.save('trolley-rights-annex-es.svg')

for lang in ['es','en']:
    master(lang);trolley(lang);continuity(lang);loop(lang);share(lang)
trolley_annex()

originals={
 'download(5).svg':'original-context-en.svg',
 'download(20261231-084600).svg':'original-trolley-en.svg',
 'download(20261231-084603).svg':'original-judicial-overlap-en.svg',
 'download(20261231-084636).svg':'original-institutional-loop-en.svg'}
for src,dest in originals.items():shutil.copyfile(UPLOAD/src,OUT/dest)

def manifest():
    entries=[]
    for p in sorted(OUT.iterdir()):
        if p.suffix not in ['.svg','.png']:continue
        entries.append({'file':p.name,'size_bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'status':'unchanged_user_supplied_original' if p.name.startswith('original-') else 'new_explanatory_diagram','language':'es' if '-es.' in p.name else 'en'})
    source_files=[]
    for name in ['build_visuals.py','visual-captions.json']:
        p=OUT/name
        if p.exists():source_files.append({'file':name,'size_bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
    (OUT/'visual-manifest.json').write_text(json.dumps({'date':'2026-12-31','purpose':'S1427/2026 website context and future review annexes','evidential_status':'Explanatory diagrams; attributed allegations and separately identified judicial findings. Not proof of a causal link, criminal intent, agreement or collective culpability.','original_mapping':originals,'files':entries,'source_files':source_files},ensure_ascii=False,indent=2)+'\n')
manifest()
