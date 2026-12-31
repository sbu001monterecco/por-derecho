"""Generate or check additive bilingual sections on the existing public routes.
Use --apply for initial insertion. Default verifies the exact generated section.
The V5 binary, earlier notices and the history of the two decisions stay separate.
"""
from pathlib import Path
from html import escape
import argparse, re, posixpath

ROOT = Path(__file__).resolve().parents[1]
MARK = "pd-s1427-record"
ROUTES = {
    "home": ('en/index.html', 'es/index.html'),
    "r33": ('en/r33-truth-machine-visual/index.html', 'es/r33-maquina-verdad-visual/index.html'),
    "truth": ('en/truth-machine/index.html', 'es/maquina-verdad/index.html'),
    "objectives": ('en/recovery-restitution-objectives/index.html', 'es/objetivos-recuperacion-restitucion/index.html'),
    "valencia": ('en/caixabank-valencia-claim/index.html', 'es/reclamacion-caixabank-valencia/index.html'),
    "lender": ('en/lender-of-record/index.html', 'es/acreedor-de-registro/index.html'),
    "counsel": ('en/cuatrecasas-sun-park/index.html', 'es/cuatrecasas-sun-park/index.html'),
    "pwc": ('en/pwc-canarias-carlos-saavedra-sun-park/index.html', 'es/pwc-canarias-carlos-saavedra-sun-park/index.html'),
    "fiscal": ('en/public-prosecution-communications-proceedings/index.html', 'es/fiscalia-comunicaciones-procedimientos/index.html'),
    "laj": ('en/insolvency-36-2012-laj/index.html', 'es/concurso-36-2012-laj/index.html'),
    "oversight": ('en/insolvency-36-2012-institutional-accountability/index.html', 'es/concurso-36-2012-responsabilidad-institucional/index.html'),
    "atlas": ('en/public-authority-unitary-case-reconstruction/index.html', 'es/reconstruccion-unitaria-autoridades-publicas/index.html'),
    "control": ('en/sun-park-material-control-chronology/index.html', 'es/cronologia-control-material-sun-park/index.html'),
    "npl": ('en/ph122-cerberus-haya-bankia-external-perimeter/index.html', 'es/perimetro-ph122-cerberus-haya-bankia-externo/index.html'),
    "ac": ('en/insolvency-36-2012-insolvency-administrator/index.html', 'es/concurso-36-2012-administrador-concursal/index.html'),
    "rights": ('en/insolvency-36-2012-registry-ob-rem-notice/index.html', 'es/concurso-36-2012-aviso-registro-ob-rem/index.html'),
    "removal": ('en/insolvency-36-2012-ac-opposition-lpb-appeal-september-2026/index.html', 'es/concurso-36-2012-oposicion-ac-apelacion-lpb-septiembre-2026/index.html'),
    "judgment": ('en/calificacion-rpl-2523-judgment-1427-2026/index.html', 'es/calificacion-rpl-2523-sentencia-1427-2026/index.html'),
    "map": ('en/calificacion-rpl-2523-evidence-map/index.html', 'es/calificacion-rpl-2523-mapa-prueba/index.html'),
    "court": ('en/insolvency-36-2012-ap-section-4/index.html', 'es/concurso-36-2012-ap-seccion-4/index.html'),
    "prof": ('en/prosecutorial-professional-evidence-pwc-grant-thornton-rsm/index.html', 'es/fiscalia-evidencia-profesional-pwc-grant-thornton-rsm/index.html'),
    "command": ('en/recovery-command-center/index.html', 'es/centro-mando-recuperacion/index.html'),
    "room": ('en/asset-recovery-situation-room/index.html', 'es/sala-situacion-recuperacion-activos/index.html'),
}
LABEL = {
"home": ("Home","Inicio"), "judgment": ("Judgment 1427/2026","Sentencia 1427/2026"),
"map": ("Classification evidence","Prueba de calificación"),"court": ("Section Four","Sección Cuarta"),
"r33": ("R33 passages","Pasajes de R33"),"truth": ("Truth Machine","Máquina de la Verdad"),
"command": ("Recovery Command","Centro de Mando"),"room": ("Estate and distribution","Masa y reparto"),
"objectives": ("Restitution","Restitución"),"valencia": ("Valencia claim","Demanda de Valencia"),
"lender": ("Creditor identity","Identidad del acreedor"),"npl": ("Credit transfers","Cesiones de crédito"),
"counsel": ("Cuatrecasas","Cuatrecasas"),"pwc": ("PwC","PwC"),"prof": ("Expert evidence","Prueba pericial"),
"fiscal": ("Prosecution records","Actuaciones de Fiscalía"),"laj": ("Court office","Oficina judicial"),
"oversight": ("Accountability","Responsabilidad institucional"),"atlas": ("Attribution","Atribución"),
"control": ("Sun Park chronology","Cronología de Sun Park"),"ac": ("Administrator","Administración concursal"),
"rights": ("Property rights","Derechos reales"),"removal": ("RPL 3304/2025","RPL 3304/2025")
}
# One shared set of editorial pairs. The public rendering has no dependency on a search service.
TOPICS = {
"court": ("What Section Four confirmed","Qué confirmó la Sección Cuarta",
"Section Four dismissed the appeals in RPL 2523/2025. It upheld the insolvency classification and the orders against the affected parties. It treated criticism of the administrator as outside this incident (ground 17). That leaves removal and remuneration to their own proceedings.",
"La Sección Cuarta desestimó los recursos del RPL 2523/2025 y confirmó la calificación y los pronunciamientos sobre los afectados. Consideró que las críticas a la administración concursal excedían el objeto del incidente (fundamento 17). La separación y los honorarios siguen sus propias vías.","map removal oversight"),
"map": ("What the appellate court distinguished","Qué distinguió la Sala",
"The court upheld the finding about missing accounting books. The separate allegation about annual accounts had failed. For cooperation, the disputed gap concerned records supporting specific receivables after liquidation began. The court did not find that no accounts were ever delivered. See pp. 13–16 and 19–21.",
"La Sala confirmó la falta de libros contables. La imputación distinta sobre cuentas anuales había sido desestimada. En colaboración, faltaban justificantes de créditos concretos tras abrirse la liquidación. La Sala no afirmó que nunca se hubiera entregado contabilidad. Véanse las pp. 13–16 y 19–21.","court r33 truth prof"),
"r33": ("Which statements entered the judgment?","¿Qué afirmaciones llegaron a la sentencia?",
"R33 is the administrator’s September 2026 opposition in RPL 3304/2025. It postdates S163/2023. Its account of the pending classification appeal is historical. R33 (pp. 8–9) reproduces the 3 January 2018 accounting request and items 1–3 of the reply. S1427 (pp. 19–21) cites a separate 18 January request about receivables. The repeated wording in the 30 January reply does not establish adoption of R33.",
"R33 es la oposición de la administración concursal de septiembre de 2026 en el RPL 3304/2025. Es posterior a S163/2023. Su referencia al recurso pendiente es histórica. R33 (pp. 8–9) reproduce el requerimiento contable de 3 de enero de 2018 y los puntos 1–3 de la respuesta. S1427 (pp. 19–21) cita otro requerimiento de 18 de enero sobre créditos. La frase repetida en la respuesta de 30 de enero no prueba la adopción de R33.","removal truth map ac"),
"truth": ("Test a claim against both judgments","Contrastar una afirmación con ambas sentencias",
"Take the allegation that records were withheld. Compare the original request, the reply and the missing attachments with the administrator’s position, the prosecutor’s opinion, both judgments and the grounds of appeal. A recorded reply rules out total silence. It cannot prove delivery of every document.",
"Ante la alegación de falta de entrega, compárense requerimiento, respuesta y anexos pendientes con la posición de la administración concursal, el dictamen fiscal, las dos sentencias y los motivos de apelación. Una respuesta documentada descarta el silencio total. No acredita la entrega de todos los documentos.","r33 map fiscal atlas"),
"objectives": ("Separate recovery accounts","Cuentas de recuperación separadas",
"Track the estate’s award, rent enforcement, independent property rights, business income and any restitution claim separately. For each, identify the claimant, payer, period, net loss, offsets and sums actually received. A shared amount is a reason to reconcile the accounts before combining losses.",
"Separar la indemnización de la masa, la ejecución de rentas, los derechos independientes, los ingresos de explotación y la restitución. Identificar titular, obligado, período, perjuicio neto, compensaciones y cobros. La coincidencia de importes exige conciliar las cuentas antes de acumular perjuicios.","room command rights control"),
"valencia": ("What the pledge evidence can establish","Qué acredita la prueba de la prenda",
"S163 (ground 7) accepted that LPB could not freely dispose of the pledged funds. It cited expert evidence about the bank’s application of €405,000 to mortgage and swap balances following the 2010 loan. Reconcile the 2008 instruments, disbursement and individual postings with the €19,140.25 reported balance. The classification ruling does not settle ORD 1859/2023.",
"S163 (fundamento 7) aceptó que LPB no podía disponer libremente de los fondos pignorados. Citó la pericial sobre la aplicación bancaria de 405.000 € a saldos hipotecarios y de la permuta tras el préstamo de 2010. Contrastar contratos de 2008, desembolso y asientos con el saldo declarado de 19.140,25 €. La calificación no resuelve el ORD 1859/2023.","lender npl prof laj"),
"lender": ("Who held which claim?","¿Quién era titular de cada crédito?",
"Distinguish the original lender, Bankia, CaixaBank, any distressed-debt purchaser and any servicer. Check the instrument, transfer date, account, security and creditor list for each balance. Participation in Valencia or an access request in Las Palmas cannot establish entitlement to the indemnity.",
"Distinguir al prestamista inicial, Bankia, CaixaBank, posibles adquirentes de deuda dudosa y gestores. Para cada saldo, comprobar título, fecha de cesión, cuenta, garantía y lista de acreedores. Intervenir en Valencia o pedir acceso en Las Palmas no acredita derecho a la indemnización.","valencia npl room"),
"npl": ("Trace the loan before tracing distributions","Seguir el préstamo antes del reparto",
"An NPL portfolio transaction is a lead. Identify the specific facility on the transfer schedule and reconcile security, outstanding balance and subsequent assignments. Keep purchase price separate from claim value and estate distributions. No individual facility is attributed by association.",
"Una operación de cartera de créditos dudosos orienta la búsqueda. Identificar el préstamo en el anexo de cesión y conciliar garantía, saldo y cesiones posteriores. Separar precio de adquisición, valor del crédito y reparto concursal. La asociación por sí sola no identifica el préstamo.","lender valencia room"),
"counsel": ("What did the advisers know, and when?","¿Qué conocían los asesores y cuándo?",
"Compare instructions and contemporaneous work product with financing, restructuring and operating events. Reconcile accrued unbilled work and time records with estimates, proformas, retainers, invoices, write-offs and enforcement instruments. An estimate is not earned work. The date of an invoice alone cannot establish when advice was given or used.",
"Cotejar encargos y trabajos contemporáneos con financiación, reestructuración y explotación. Conciliar trabajo devengado sin facturar y partes de horas con estimaciones, proformas, provisiones, facturas, bajas y títulos ejecutivos. Una estimación no acredita devengo. La fecha de factura no determina cuándo se asesoró ni el uso del consejo.","prof control valencia"),
"pwc": ("Separate the engagement from the evidence","Distinguir el encargo de la prueba",
"For each professional, check the engagement, date, work delivered, witness summons, actual testimony and judicial treatment. A witness listing proves neither attendance nor acceptance of an opinion. S1427’s treatment of rent and maintenance reports on p. 13 cannot be attributed to a firm by association.",
"Para cada profesional, verificar encargo, fecha, trabajo entregado, citación, declaración efectiva y valoración judicial. Figurar en una lista no acredita comparecencia ni aceptación del dictamen. No cabe atribuir a una firma por asociación la valoración de informes de renta y mantenimiento de la p. 13 de S1427.","prof counsel map"),
"prof": ("How the court weighed expert evidence","Cómo valoró la Sala la prueba pericial",
"The appellants relied on maintenance costs and preservation of the complex. Section Four treated maintenance as a separate contractual duty. It found market rent irrelevant to the omission examined and found that the cost evidence omitted operating benefits (pp. 12–13). Verify the rent ledger, invoices and net operating receipts independently.",
"Los apelantes invocaron gastos de mantenimiento y conservación. La Sala consideró el mantenimiento una obligación contractual distinta. Juzgó irrelevante la renta de mercado para la omisión examinada y apreció que faltaban los beneficios de explotación en el análisis de costes (pp. 12–13). Contrastar rentas, facturas y cobros netos.","pwc counsel valencia map"),
"fiscal": ("Territorial referral and the missing receipt","Remisión territorial y acuse pendiente",
"The Area Prosecutor’s notice dated 21 October records receipt of E.G. 19/26 on 18 February, opening E.G. 30/26 to examine territorial competence, and forwarding on 16 October for incorporation into DI 22/26 in Las Palmas. A copy arrived on 21 December. The 18 November decree joins two other submissions and maintains the archive. It does not identify the E.G. 30/26 attachments as examined. Check the receiving index, decision, service and available remedy separately.",
"El oficio de la Fiscalía de Área de 21 de octubre recoge la recepción del E.G. 19/26 el 18 de febrero, la apertura del E.G. 30/26 por competencia territorial y su remisión el 16 de octubre para incorporarlo a las DI 22/26 de Las Palmas. Se recibió copia el 21 de diciembre. El decreto de 18 de noviembre une otros dos escritos y mantiene el archivo. No identifica como examinados los anexos del E.G. 30/26. Comprobar índice de entrada, decisión, notificación y posibles recursos por separado.","oversight atlas truth"),
"laj": ("Court access and the merits","Acceso al expediente y fondo del asunto",
"The 9 December court-office order records CaixaBank’s request and refuses the access sought for lack of demonstrated legitimate interest. Check which documents reached which decision-maker. The access decision determines neither the Valencia claim nor the destination of the award.",
"La resolución de la oficina judicial de 9 de diciembre incorpora la solicitud de CaixaBank y deniega el acceso pedido por falta de interés legítimo acreditado. Identificar qué documentos llegaron a cada responsable. Esta decisión no resuelve la demanda de Valencia ni el destino de la indemnización.","oversight valencia court"),
"oversight": ("Notice, individual duty and response","Conocimiento, deber individual y respuesta",
"For each official, establish what arrived, when it was available, the person’s competence and actual response. Examine any duty under article 262 LECrim against the particular facts known, its scope, exceptions and any prior report. Routing alone establishes neither personal knowledge nor criminal liability.",
"Identificar para cada responsable qué llegó, cuándo estuvo disponible, su competencia y su respuesta efectiva. Examinar el posible deber del artículo 262 LECrim a la luz de hechos conocidos, alcance, excepciones y comunicaciones previas. La remisión no acredita por sí sola conocimiento individual ni responsabilidad penal.","fiscal laj atlas"),
"atlas": ("Attribution by act and capacity","Atribución por acto y condición",
"Follow the alleged transfer of control or economic benefit back to the instrument, holder and decision. Then trace each person’s notice, authority, act or omission and possible lawful explanation forward. Keep an insolvency finding separate from a criminal allegation and from proof of payment.",
"Partir del supuesto traslado de control o beneficio y localizar título, titular y decisión. Seguir después el conocimiento, facultades, acción u omisión y posible explicación lícita de cada persona. Separar el pronunciamiento concursal, la alegación penal y la prueba de pago.","control rights oversight truth"),
"control": ("Two dates answer different questions","Dos fechas para preguntas distintas",
"Gil Marer alleges de facto control and exploitation of the existing Sun Park hotel by 7 June 2018 at the latest. This is his investigative date. The reported MYND Yaiza opening on 16 December 2022 marks a later brand event. Test earlier possession, operations, receipts and public funding against separate records. The appellate ruling does not establish the alleged takeover.",
"Gil Marer sitúa el supuesto control y explotación de hecho del hotel Sun Park a más tardar el 7 de junio de 2018. Es su referencia de investigación. La apertura comunicada de MYND Yaiza el 16 de diciembre de 2022 corresponde a la marca posterior. Contrastar posesión, explotación, ingresos y financiación pública anteriores con sus propios documentos. El fallo no acredita la toma de control alegada.","rights objectives atlas"),
"ac": ("Liquidation and the estate account","Liquidación y cuenta de la masa",
"The 28 September 2023 report recorded €2,098 in cash and no unpaid claims against the estate. In R33 the administrator also referred to unpaid insolvency claims. These categories differ. Reconcile the remaining liabilities, the IGIC refund request, remuneration and each receipt before drawing conclusions about the estate today.",
"El informe de 28 de septiembre de 2023 indicaba 2.098 € en tesorería y ningún crédito contra la masa pendiente. En R33 la administración concursal aludió a créditos concursales impagados. Son categorías distintas. Conciliar pasivo, solicitud de devolución del IGIC, honorarios y cobros antes de valorar el saldo actual.","removal room oversight"),
"rights": ("One hotel, distinct rights","Un hotel, derechos distintos",
"The lease discussed on pp. 11–12 covers 159 apartments, 29 premises and four pools. Do not equate that list with all 262 registered properties. Check each title and any ob rem link against separate records for the owners’ community, the operating community, possession and actual use.",
"El contrato de las pp. 11–12 comprende 159 apartamentos, 29 locales y cuatro piscinas. Ese listado no equivale a las 262 fincas registrales. Contrastar cada título y vínculo ob rem con los documentos diferenciados de la comunidad de propietarios, la comunidad de explotación, la posesión y el uso efectivo.","control valencia atlas"),
"removal": ("Two appeals with different objects","Dos recursos con objeto distinto",
"RPL 3304/2025 concerns the administrator’s removal. In R33, Previo II, the administrator linked completion of the insolvency to the classification appeal. S1427 disposed of that appeal in RPL 2523/2025. It did not determine the removal claim (p. 22).",
"El RPL 3304/2025 trata de la separación de la administración concursal. En R33, Previo II, la administración vinculó la conclusión del concurso al recurso de calificación. S1427 resolvió este último en el RPL 2523/2025. No decidió la separación (p. 22).","ac r33 court"),
"command": ("From order to payment","Del fallo al pago",
"Start with the recipient specified in the judgment. Compare the estate bank statement, ledger and payment orders with current creditor and fee records. The owner asks who would ultimately benefit. No distribution is established here.",
"Partir del destinatario indicado en el fallo. Cotejar extracto bancario, mayor y órdenes de pago con los créditos y honorarios vigentes. El titular pregunta quién se beneficiaría en última instancia. Aquí no se acredita un reparto.","room objectives lender ac"),
"room": ("What would prove a distribution?","¿Qué acreditaría un reparto?",
"A payment into the estate would establish only the first step. Trace any onward transfer to the governing order, entitlement and recipient. Compare rent enforcement and damages before counting any recovery twice.",
"Un ingreso en la masa solo acreditaría el primer paso. Vincular cada transferencia posterior a la resolución, el derecho y el perceptor. Conciliar ejecución de rentas e indemnización antes de contar dos veces un cobro.","command objectives lender ac")
}

def section(key, lang):
    path = ROUTES[key][lang]
    def tr(a,b):return (a,b)[lang]
    def link(k, text=None, other=False, fragment=None):
        idx=1-lang if other else lang
        target=ROUTES[k][idx]
        rel=posixpath.relpath(posixpath.dirname(target),posixpath.dirname(path))+'/'
        if path==target: rel=''
        if fragment is None:
            fragment='pd-s1427-flow' if k in ('room','command') else MARK
        return ('<a style="color:#07574f;text-decoration:underline;text-underline-offset:3px;'
                'font:650 0.96rem/1.48 system-ui,sans-serif;display:inline-block;padding:7px 3px" href="'
                +rel+'#'+fragment+'">'+escape(text or LABEL[k][idx])+'</a>')
    def bars(pairs):
        return '<div style="display:flex;flex-wrap:wrap;gap:12px;margin:14px 0">'+''.join(
            '<div style="flex:1 1 152px;min-width:0;border-top:3px solid #19766b;padding:10px 8px;background:#fff">'
            +'<strong style="display:block;color:#17544d;font:700 0.92rem/1.4 system-ui,sans-serif">'+escape(a)+'</strong>'
            +'<span style="display:block;margin-top:5px;color:#14373c;font:400 0.96rem/1.45 system-ui,sans-serif">'+escape(b)+'</span></div>'
            for a,b in pairs)+'</div>'
    def paragraph(s):return '<p style="font:400 1rem/1.6 system-ui,sans-serif;color:#163239;max-width:83ch;margin:9px 0">'+escape(s)+'</p>'
    def sub(s):return '<h3 style="color:#153b40;font:700 1.15rem/1.35 system-ui,sans-serif;margin:19px 0 6px">'+escape(s)+'</h3>'
    def nav(a):return '<div style="display:flex;flex-wrap:wrap;gap:3px 17px;border-top:1px solid #98bdb5;padding:6px 0 0;margin-top:12px">'+''.join(a)+'</div>'
    def resource(target, text):
        target_path, marker, fragment = target.partition('#')
        rel=posixpath.relpath(target_path,posixpath.dirname(path))
        if target_path.endswith('/'):rel+='/'
        if marker:rel+='#'+fragment
        return ('<a style="color:#07574f;text-decoration:underline;text-underline-offset:3px;'
                'font:650 0.96rem/1.48 system-ui,sans-serif;display:inline-block;padding:7px 3px" href="'
                +escape(rel,quote=True)+'">'+escape(text)+'</a>')
    def context_links():
        return [
            resource(tr('en/sun-park-band-2/#band2-original-20261229','es/sun-park-banda-2/#band2-original-20261229'),tr('Band 2: assets and corrections','Banda 2: activos y correcciones')),
            resource(tr('en/wall-of-harm/','es/muro-del-dano/'),tr('Wall of Harm','Muro del Daño')),
            resource(tr('en/acosta-matos-media-property-remedies/','es/acosta-matos-medios-propiedad-remedios/'),tr('Public Trolley background','Antecedentes públicos del tranvía')),
            resource(tr('en/sun-park-rights/#p0-current-public','es/derechos-sun-park/#p0-current-public'),tr('P0: public record','P0: expediente público'))]
    def position(expanded=False):
        text=paragraph(tr(
            'Gil Marer alleges a pattern of knowing judicial injustice (prevaricación) and institutional protection of the Acosta Matos–RIC economic perimeter. He maintains that the specific acts identified in the record have helped consolidate the displacement of rights, income and capacity to defend those rights described in the Wall of Harm.',
            'Gil Marer denuncia un patrón de presunta prevaricación judicial y protección institucional del perímetro económico Acosta Matos–RIC. Sostiene que las actuaciones concretas identificadas en el expediente han contribuido a consolidar el desplazamiento de derechos, ingresos y capacidad de defensa descrito en el Muro del Daño.'))
        if expanded:
            text+=paragraph(tr(
                'The allegation is that certain unjust decisions were knowingly issued and helped protect that economic perimeter.',
                'La alegación es que determinadas resoluciones injustas se habrían dictado a sabiendas y habrían contribuido a proteger ese perímetro económico.'))
        text+=paragraph(tr(
            'This is an express allegation, not a crime established by a court. Its scope is institutional; attribution is examined by person, function and decision.',
            'Es una alegación expresa, no un delito declarado probado. Su alcance es institucional; la atribución se examina por persona, función y resolución.'))
        text+=paragraph(tr(
            'On 17 December 2026 Section Four dismissed the appeals and confirmed the insolvency classification. This is an insolvency judgment, not a criminal conviction. Its adverse findings remain part of the record.',
            'El 17 de diciembre de 2026 la Sección Cuarta desestimó los recursos y confirmó la calificación concursal. Es una sentencia concursal, no una condena penal. Sus pronunciamientos adversos siguen formando parte del expediente.'))
        if expanded:
            text+=paragraph(tr(
                'The confirmed orders require Gil Marer to compensate LPB’s insolvency estate in the amount of €3,032,010.34 plus interest and impose a ten-year disqualification running from finality. Finality is not established here. The full person-specific findings and consequences remain below.',
                'Los pronunciamientos confirmados obligan a Gil Marer a indemnizar a la masa activa de LPB con 3.032.010,34 € más intereses e imponen una inhabilitación de diez años desde la firmeza. No se acredita aquí la firmeza. Los pronunciamientos y consecuencias completos, diferenciados por persona, se conservan más abajo.'))
            text+=nav([link(key,tr('Read the complete judgment','Leer la sentencia completa'),fragment='document'),resource('assets/evidence/s1427-2026/S1427-2026_RPL2523-2025_redacted_v5.pdf',tr('Download the public judgment PDF','Descargar el PDF público de la sentencia')),link('map',tr('Disputed grounds and contrary evidence','Motivos discutidos y pruebas en contrario'))])
        text+=paragraph(tr(
            'Band 2 identifies the assets, financing and third-party interests that this hypothesis requires examining. The Trolley analysis asks whether rights were sacrificed to sustain those interests and which lawful alternatives could preserve both.',
            'Banda 2 identifica los activos, la financiación y los intereses de terceros que esta hipótesis exige examinar. El análisis del tranvía pregunta si se sacrificaron derechos para sostener esos intereses y qué alternativas legales podían preservar ambos.'))
        return text
    switch=link(key,tr("Español","English"),True)
    if key=='home':
        title=tr('S1427/2026: the ruling and our allegation of knowing judicial injustice','S1427/2026: el fallo y nuestra denuncia de prevaricación')
        body=position()
        body+=paragraph(tr('The question remains open: who would ultimately receive any payment, and under what entitlement?','Sigue abierta la pregunta: ¿a quién llegaría cualquier pago y por qué título?'))
        body+=nav([link('judgment',tr('Read the judgment and the allegation','Leer la sentencia y la denuncia')),link('judgment',tr('Open redacted PDF reader','Abrir visor con ocultaciones'),fragment='document'),resource('assets/s1427-context-20261231/S1427_Contexto_Denuncia_Unitaria_Anexo_ES_20261231_V2.pdf',tr('Spanish explanatory annex V2 · for review, not filed','Anexo explicativo V2 en español · para revisión, no presentado'))]+context_links()+[link(k) for k in ('court','map','truth','command')]+[switch])
    elif key=='judgment':
        title=tr('S1427/2026: the ruling and our allegation of knowing judicial injustice','S1427/2026: el fallo y nuestra denuncia de prevaricación')
        body=position(expanded=True)
        body+=nav([link('room'),link('r33'),switch])
        body+=nav(context_links())
        diagram='assets/s1427-context-20261231/institutional-context-'+tr('en','es')+'.svg'
        diagram_href=posixpath.relpath(diagram,posixpath.dirname(path))
        body+='<figure id="pd-s1427-context-visual" style="margin:20px 0;padding:16px;background:#fff;border:1px solid #b8cfca;border-radius:8px">'
        body+='<a href="'+diagram_href+'"><img src="'+diagram_href+'" alt="'+escape(tr(
            'Diagram of the alleged Sun Park patrimonial displacement: affected rights, three institutional tracks, possible continuity of control and economic benefit, the Wall of Harm and alleged feedback from third-party exposure.',
            'Esquema de la hipótesis de desplazamiento patrimonial en Sun Park: derechos afectados, tres vías institucionales, posible continuidad del control y beneficio económico, Muro del Daño y retroalimentación alegada por la exposición de terceros.'),quote=True)+'" style="display:block;width:100%;height:auto;max-width:760px;margin:0 auto;background:#fff" /><span style="display:block;margin-top:10px;font-weight:650">'+escape(tr('Open the full context diagram','Abrir el esquema de contexto completo'))+'</span></a>'
        body+='<figcaption style="margin-top:12px;color:#163239;font:400 .95rem/1.55 system-ui,sans-serif">'+escape(tr(
            'The allegation: patrimonial displacement followed by successive institutional protection. The diagram connects disputed Sun Park rights with judicial, prosecutorial and administrative acts, the Band 2 economic perimeter and the effects recorded in the Wall of Harm. Dashed connections represent alleged causal links requiring evidence for each act, person, knowledge, power and benefit. Open the image to enlarge it.',
            'La hipótesis que se denuncia: desplazamiento patrimonial y protección institucional sucesiva. El esquema conecta los derechos discutidos en Sun Park con actuaciones judiciales, fiscales y administrativas, el perímetro económico de Banda 2 y los efectos descritos en el Muro del Daño. Las líneas discontinuas representan nexos causales alegados que deben contrastarse por acto, persona, conocimiento, competencia y beneficio. Abra la imagen para ampliarla.'))+'</figcaption></figure>'
        body+=sub(tr('What must be tested, act by act','Qué debe contrastarse, acto por acto'))
        body+=paragraph(tr(
            'For every decision, identify the alleged incentive, the decision-maker’s actual knowledge and powers, the stated public rationale, the right-holder and the effect on that right. Distinguish incidental harm from the alleged use of a person’s rights as a means to protect another interest. Establish who relied on an earlier decision, what protection it actually provided and who benefited.',
            'En cada resolución deben identificarse el incentivo alegado, el conocimiento y las facultades de quien decidió, la razón pública invocada, el titular del derecho y el efecto sobre ese derecho. Debe distinguirse el daño incidental del uso alegado de los derechos de una persona como medio para proteger otro interés. Hay que acreditar quién se apoyó en una resolución anterior, qué protección produjo y quién se benefició.'))
        body+=paragraph(tr(
            'Compare lawful alternatives capable of preserving activity, employment and rights, together with cumulative effects and contrary evidence. The open gap is the decision-specific evidential link between knowledge, power, alleged injustice and benefit. Neither an adverse ruling, personal continuity nor the scale of the economic interests establishes intent or collective criminal responsibility by itself.',
            'Deben contrastarse las alternativas legales capaces de preservar actividad, empleo y derechos, junto con los efectos acumulados y las pruebas en contrario. Sigue abierto el nexo probatorio, para cada decisión, entre conocimiento, competencia, injusticia alegada y beneficio. Ni un fallo adverso, ni la continuidad personal, ni la magnitud de los intereses económicos prueban por sí solos intención o responsabilidad penal colectiva.'))
        body+=sub(tr('Three distinctions that the allegation must confront','Tres precisiones que la denuncia debe afrontar'))
        rows=[
            (resource('evidence/jv-1260-2011/full-text/AP89-2014-JV1260-sentencia-redacted.md',tr('S89/2014, p. 1: public transcription','S89/2014, p. 1: transcripción pública'))+'<br>'+resource('assets/evidence/s1427-2026/S1427-2026_RPL2523-2025_redacted_v5.pdf#page=1','S1427/2026, p. 1'),
             tr('Jesús Ángel Suárez Ramos was the reporting magistrate in S89/2014 and presided over the panel in S1427/2026. Tomás González Marcos was the reporting magistrate in the latter.','Jesús Ángel Suárez Ramos fue ponente en S89/2014 y presidió el tribunal de S1427/2026. Tomás González Marcos fue el ponente de esta última.'),
             tr('Personal continuity is documented; it does not establish what was deliberated, knowledge of every later fact or intent. The two decisions have distinct objects.','La continuidad personal está documentada; no acredita el contenido de las deliberaciones, el conocimiento de todo hecho posterior ni la intención. Las dos resoluciones tienen objetos distintos.')),
            (resource('assets/evidence/s1427-2026/S1427-2026_RPL2523-2025_redacted_v5.pdf#page=22','S1427/2026, FJ XVII, p. 22'),
             tr('The court left criticism of the insolvency administrator’s conduct outside the object of the classification incident.','La Sala dejó fuera del objeto del incidente de calificación las críticas a la actuación de la administración concursal.'),
             tr('That delimitation is neither an exoneration of the administrator nor proof of shielding. The actual reasoning, competence, alternatives and separate remedy must be examined.','Esa delimitación no exonera a la administración concursal ni prueba un blindaje. Deben examinarse su motivación, competencia, alternativas y vía separada.')),
            (resource(tr('en/matkator-extraconcursal-core/#matkator-s233','es/matkator-nucleo-extraconcursal/#matkator-s233'),tr('S233/2020: Matkator procedural record','S233/2020: itinerario procesal de Matkator')),
             tr('Section Five annulled proceedings from 6 November 2018 so that Matkator’s unresolved application to intervene could be decided. This was real procedural relief.','La Sección Quinta anuló lo actuado desde el 6 de noviembre de 2018 para que se resolviera la petición de intervención de Matkator pendiente. Fue un remedio procesal real.'),
             tr('It did not restore property, use or income on the merits. This procedural relief does not decide the separate allegation of instrumentalisation or establish the correctness or impartiality of other acts.','No restituyó materialmente la propiedad, el uso ni las rentas. Este remedio procesal no resuelve la alegación distinta de instrumentalización ni acredita la corrección o imparcialidad de otras actuaciones.'))]
        body+='<div id="pd-s1427-counterproof" role="region" aria-label="'+escape(tr('Source-linked contrary evidence and limits','Pruebas en contrario y límites con fuentes'),quote=True)+'" tabindex="0" style="overflow-x:auto;margin:12px 0"><table style="width:100%;min-width:560px;border-collapse:collapse;font:400 .94rem/1.5 system-ui,sans-serif;color:#163239"><thead><tr>'
        body+=''.join('<th scope="col" style="padding:12px;border:1px solid #a9c5be;background:#dcece7;text-align:left">'+escape(t)+'</th>' for t in (tr('Source','Fuente'),tr('What is established','Qué consta'),tr('Limit and contrary evidence','Límite y prueba en contrario')))
        body+='</tr></thead><tbody>'+''.join('<tr><th scope="row" style="padding:12px;border:1px solid #a9c5be;background:#fff;text-align:left;vertical-align:top">'+source+'</th><td style="padding:12px;border:1px solid #a9c5be;vertical-align:top">'+escape(fact)+'</td><td style="padding:12px;border:1px solid #a9c5be;vertical-align:top">'+escape(limit)+'</td></tr>' for source,fact,limit in rows)+'</tbody></table></div>'
        body+=paragraph(tr(
            'Current documented follow-up: the public Matkator record reports that Court of First Instance No. 5 in Arrecife refused intervention on 2 October 2020 and on 20 October required proof of the deposit for the reconsideration application (reposición). The subsequent outcome remains unverified.',
            'Continuación documentada actual: el expediente público de Matkator recoge que el Juzgado de Primera Instancia n.º 5 de Arrecife denegó la intervención el 2 de octubre de 2020 y el 20 de octubre requirió acreditar el depósito de la reposición. El resultado posterior continúa sin verificar.'))
        body+=resource(tr('en/matkator-extraconcursal-core/#matkator-s233','es/matkator-nucleo-extraconcursal/#matkator-s233'),tr('Source: current public Matkator record','Fuente: expediente público actual de Matkator'))
        body+=sub(tr('Explore the three supporting diagrams','Examinar los tres esquemas de apoyo'))
        body+='<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr));gap:16px;margin:12px 0">'
        for stem,heading,caption in [
            ('trolley-rights',tr('Rights and economic continuity','Derechos y continuidad económica'),tr(
                'The Trolley hypothesis asks whether rights were used to sustain other interests and which lawful alternatives could preserve both. It is not a quotation from a decision-maker.',
                'La hipótesis del tranvía pregunta si se utilizaron derechos para sostener otros intereses y qué alternativas legales podían preservar ambos. No es una cita de un decisor.')),
            ('judicial-continuity',tr('Personal continuity, distinct roles','Continuidad personal, funciones distintas'),tr(
                'Suárez Ramos appears as reporting magistrate in S89/2014 and presiding magistrate in S1427/2026. This overlap does not determine knowledge, deliberations or intent.',
                'Suárez Ramos figura como ponente en S89/2014 y presidente en S1427/2026. Esta coincidencia no determina conocimiento, deliberaciones ni intención.')),
            ('institutional-reinforcement',tr('Alleged successive reinforcement','Refuerzo sucesivo alegado'),tr(
                'Each alleged connection requires the earlier decision, its actual scope, later reliance and resulting effect. Acosta Matos, RICPE, Hotel New Trend and MYND retain distinct roles and responsibilities.',
                'Cada nexo alegado exige identificar la resolución anterior, su alcance real, el uso posterior y su efecto. Acosta Matos, RICPE, Hotel New Trend y MYND conservan funciones y responsabilidades diferenciadas.'))]:
            graphic=posixpath.relpath('assets/s1427-context-20261231/'+stem+'-'+tr('en','es')+'.svg',posixpath.dirname(path))
            body+='<figure style="margin:0;padding:14px;background:#fff;border:1px solid #b8cfca;border-radius:8px;min-width:0"><h4 style="margin:0 0 10px;color:#153b40;font:700 1rem/1.4 system-ui,sans-serif">'+escape(heading)+'</h4><a href="'+graphic+'"><img src="'+graphic+'" alt="'+escape(heading+'. '+caption,quote=True)+'" loading="lazy" style="width:100%;height:280px;object-fit:contain;display:block;background:#fff" /><span style="display:block;margin-top:10px;font-weight:650">'+escape(tr('Open the full diagram','Abrir el diagrama completo'))+'</span></a><figcaption style="margin-top:10px;color:#163239;font:400 .94rem/1.5 system-ui,sans-serif">'+escape(caption)+'</figcaption></figure>'
        body+='</div>'
        body+='<details open style="margin:14px 0;padding:12px;background:#fff;border:1px solid #b8cfca"><summary style="cursor:pointer;font:650 .96rem/1.5 system-ui,sans-serif">'+escape(tr('Original supplied diagrams (English)','Esquemas originales aportados (inglés)'))+'</summary>'
        body+=paragraph(tr('These four original explanatory diagrams are preserved unchanged. Their arrows express the allegation; they are not judicial findings or independent proof of a causal link.','Estos cuatro esquemas explicativos originales se conservan sin cambios. Sus flechas expresan la alegación; no son pronunciamientos judiciales ni prueba independiente de un nexo causal.'))
        body+=nav([resource('assets/s1427-context-20261231/'+name,label) for name,label in [
            ('original-context-en.svg',tr('Full context','Contexto completo')),
            ('original-trolley-en.svg',tr('Trolley','Tranvía')),
            ('original-judicial-overlap-en.svg',tr('Judicial overlap','Coincidencia judicial')),
            ('original-institutional-loop-en.svg',tr('Institutional loop','Circuito institucional'))]])+'</details>'
        body+=sub(tr('Who would ultimately receive any payment?','¿A quién llegaría cualquier pago?'))
        body+=paragraph(tr(
            'The judgment awards compensation to LPB’s insolvency estate. It does not establish receipt, onward distribution or a payment link to the Acosta Matos–RIC perimeter. The bank entries, payment orders, creditor entitlements and actual recipients are needed to answer the question. Economic scale and association cannot replace that trace.',
            'El fallo reconoce una indemnización a la masa activa de LPB. No acredita su cobro, un reparto posterior ni un vínculo de pago con el perímetro Acosta Matos–RIC. Para responder hacen falta asientos bancarios, órdenes de pago, derechos de los acreedores y perceptores efectivos. La magnitud económica y la asociación no sustituyen esa trazabilidad.'))
        body+=nav([link('room',tr('Estate and distribution evidence','Prueba de masa y reparto')),resource('assets/s1427-context-20261231/S1427_Contexto_Denuncia_Unitaria_Anexo_ES_20261231_V2.pdf',tr('Spanish explanatory annex V2 · for review, not filed','Anexo explicativo V2 en español · para revisión, no presentado'))])
        body+=paragraph(tr('The annex is supporting material for review. It does not replace a principal filing or establish that a submission has been made.','El anexo es documentación de apoyo para revisión. No sustituye a un escrito principal ni acredita su presentación.'))
        body+=sub(tr('Two decisions, one confirmed order','Dos sentencias y un fallo confirmado'))
        body+=bars([
            (tr('28 Sep 2023 · S163','28 sep 2023 · S163'),tr('First instance partly allowed the request for culpable classification.','La primera instancia estimó en parte la solicitud de calificación culpable.')),
            ('RPL 2523/2025',tr('Section Four reviewed the classification in Insolvency 36/2012.','La Sección Cuarta revisó la calificación del Concurso 36/2012.')),
            (tr('17 Dec 2026 · S1427','17 dic 2026 · S1427'),tr('All appeals dismissed. Judgment affirmed in full.','Recursos desestimados. Confirmación íntegra.'))])
        body+=sub(tr('What the orders require','Qué ordenan los fallos'))
        for en,es in [
            ('The court classified the insolvency as culpable on the general ground, a substantial accounting breach, late filing and failure to cooperate. The findings vary by person. The panel expressly recorded that Gil Marer met the filing deadline after taking office (p. 18). The court determined insolvency liability. It issued no criminal conviction.',
             'El concurso se calificó como culpable por la causa general, incumplimiento contable sustancial, solicitud tardía y falta de colaboración. La atribución varía por persona. La Sala indicó que Gil Marer cumplió el plazo de solicitud tras asumir el cargo (p. 18). La Sala resolvió sobre la responsabilidad concursal. No dictó condena penal.'),
            ('Both directors were designated as affected. From finality, the disqualification lasts ten years for Gil Marer and two for the other director. It covers managing others’ assets, representing or managing others, trading and holding office or taking part in the administration or finances of commercial or industrial companies.',
             'Se declaró afectados a ambos administradores. Desde la firmeza, la inhabilitación dura diez años para Gil Marer y dos para el otro administrador. Abarca administrar bienes ajenos, representar o administrar a otras personas, ejercer el comercio y ocupar cargos o intervenir en la administración o economía de compañías mercantiles o industriales.'),
            ('The court declared Pink Canary Services an accomplice in the insolvency classification. Both directors and Pink lose any rights as insolvency creditors or creditors of the estate. Gil Marer must pay the insolvency estate of Luchy Playa Blanca (LPB) €3,032,010.34 plus statutory interest increased by two percentage points from 28 September 2023. The court made no separate deficit award.',
             'Se declaró cómplice en la calificación a Pink Canary Services. Ambos administradores y Pink pierden los derechos que tuvieran como acreedores concursales o de la masa. Gil Marer debe indemnizar a la masa activa de Luchy Playa Blanca (LPB) con 3.032.010,34 € más el interés legal incrementado en dos puntos desde el 28 de septiembre de 2023. No se impuso además la cobertura del déficit.'),
            ('No express costs award at first instance. The appellants bear appeal costs and lose the appeal deposits. S163 provides for Civil Registry entries once the judgment or disqualification is final and a Commercial Registry entry once the judgment is final. See S163 pp. 26–27 and S1427 pp. 2, 22–23.',
             'Sin expresa imposición de costas en primera instancia. Las apelantes soportan las costas de la alzada y pierden los depósitos. S163 prevé asientos en el Registro Civil tras la firmeza de la sentencia o de la inhabilitación y en el Registro Mercantil tras la firmeza de la sentencia. Véanse S163 pp. 26–27 y S1427 pp. 2 y 22–23.')]:
            body+=paragraph(tr(en,es))
        body+=sub(tr('Separate checks after judgment','Comprobaciones posteriores al fallo'))
        body+=bars([(tr('Notification','Notificación'),tr('Header dated 22 Dec. Effective service unverified.','Encabezado de 22 dic. Efectos de la notificación sin verificar.')),
                    (tr('Further remedies','Recursos'),tr('Cassation mentioned on p. 23. Filing and admission unverified.','Casación prevista en p. 23. Interposición y admisión sin verificar.')),
                    (tr('Finality','Firmeza'),tr('No certificate established here.','Sin constancia aquí de certificación.')),
                    (tr('Enforcement','Ejecución'),tr('Separate order and case file required for verification.','Comprobar resolución y expediente de ejecución.')),
                    (tr('Payment','Pago'),tr('No verified receipt or onward distribution.','Sin ingreso ni reparto posterior verificados.'))])
        body+=sub(tr('Compare the records','Contrastar los documentos'))
        body+=nav([link(k) for k in ('court','truth','removal','prof','valencia','fiscal','oversight','atlas','control','objectives','home')])
    else:
        en,es,p,q,targets=TOPICS[key]
        title=tr(en,es)
        body=paragraph(tr(p,q))
        if key=='fiscal':
            body+=bars([(tr('18 Feb','18 feb'),tr('Receipt of E.G. 19/26','Recepción del E.G. 19/26')),(tr('16 Oct','16 oct'),tr('Reported transfer of E.G. 30/26','Remisión indicada del E.G. 30/26')),(tr('DI 22/26 · Open check','DI 22/26 · Pendiente'),tr('Entry, examination and outcome for this material','Entrada, examen y decisión sobre este material'))])
        if key in ('command','room'):
            body+=nav([link(key,tr('Trace the award','Seguir la indemnización')),link('judgment')]+[link(k) for k in targets.split()]+[switch])
        else:
            body+=nav([link('judgment')]+[link(k) for k in targets.split()]+[switch])
    return ('<section id="'+MARK+'" aria-labelledby="'+MARK+'-title" style="display:block;box-sizing:border-box;grid-column:1/-1;width:calc(100% - 28px);max-width:1120px;min-width:0;margin:20px auto;padding:clamp(14px,2.4vw,27px);border-left:5px solid #12675f;background:#edf5f2;color:#163239;overflow-wrap:anywhere;scroll-margin-top:94px;text-align:left">'
       '<p style="margin:0 0 6px;color:#145c53;font:700 0.82rem/1.45 system-ui,sans-serif;letter-spacing:0.04em">S1427/2026 · RPL 2523/2025 · GC-APP-004</p>'
       '<h2 id="'+MARK+'-title" style="margin:0;color:#153b40;font:600 clamp(1.3rem,2.5vw,1.9rem)/1.2 Georgia,serif;letter-spacing:-0.01em;max-width:none">'+escape(title)+'</h2>'+body+'</section>')

def insertion(key,text):
    if key=='oversight':
        return text.index('</main>')
    return re.search(r'<main(?: [^>]*)?>',text).end()

def run(apply=False):
    for k,paths in ROUTES.items():
        for i,path in enumerate(paths):
            p=ROOT/path
            s=p.read_bytes().decode()
            block=section(k,i)
            if k=='home' and apply:
                # Move only the complete legacy insertion, with its two newlines.
                legacy='\n'+block+'\n'
                opening=('<main id="content">','<main id="contenido">')[i]
                if s.count(legacy+opening)==1 and s.count(block)==1:
                    s=s.replace(legacy+opening,opening+legacy)
                    p.write_bytes(s.encode())
            if 'id="'+MARK+'"' not in s and apply:
                a=insertion(k,s)
                s=s[:a]+'\n'+block+'\n'+s[a:]
                p.write_bytes(s.encode())
            if s.count(block)!=1 or s.count('id="'+MARK+'"')!=1:
                raise ValueError('Missing or changed S1427 section in '+path)
            if k=='home':
                target=('content','contenido')[i]
                opening='<main id="'+target+'">'
                if (s.count(opening)!=1 or s.count('id="'+target+'"')!=1 or
                        not s.startswith('\n'+block+'\n', insertion(k,s)) or
                        '<a class="skip-link" href="#'+target+'">' not in s):
                    raise ValueError('S1427 must open the skip target in '+path)
    print('S1427 verified',len(ROUTES)*2,'existing routes')
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--apply',action='store_true')
    run(args.parse_args().apply)
