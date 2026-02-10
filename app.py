from flask import Flask, render_template, request, jsonify, send_file
import json
from datetime import datetime
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT

app = Flask(__name__)

# Comprehensive IPC to BNS mapping dictionary
# Based on The Bharatiya Nyaya Sanhita, 2023 (Act No. 45 of 2023)
IPC_TO_BNS_MAPPING = {
    # CHAPTER IIA: OFFENCES AGAINST THE STATE (121-130)
    "121": {"bns": "147", "title": "Waging war against Government of India", "notes": "Definition unchanged, enhanced punishment"},
    "121A": {"bns": "148", "title": "Conspiracy to wage war", "notes": "Enhanced punishment provisions"},
    "122": {"bns": "149", "title": "Collecting arms to wage war", "notes": "Updated provisions"},
    "123": {"bns": "150", "title": "Concealing design to wage war", "notes": "Updated provisions"},
    "124": {"bns": "151", "title": "Assaulting President or Governor", "notes": "Updated provisions"},
    "124A": {"bns": "152", "title": "Sedition (now Act endangering sovereignty)", "notes": "Reformulated as 'Act endangering sovereignty, unity and integrity'"},
    "125": {"bns": "153", "title": "Waging war against foreign State at peace", "notes": "Updated provisions"},
    "126": {"bns": "154", "title": "Committing depredation on foreign State", "notes": "Updated provisions"},
    "127": {"bns": "155", "title": "Receiving property taken by war", "notes": "Updated provisions"},
    "128": {"bns": "156", "title": "Public servant allowing prisoner of war to escape", "notes": "Enhanced punishment"},
    "129": {"bns": "157", "title": "Negligently suffering prisoner of war to escape", "notes": "Updated provisions"},
    "130": {"bns": "158", "title": "Aiding escape of prisoner of war", "notes": "Enhanced punishment"},
    
    # CHAPTER VIII: OFFENCES AGAINST PUBLIC TRANQUILITY (141-160)
    "141": {"bns": "189", "title": "Unlawful assembly", "notes": "Definition unchanged"},
    "142": {"bns": "189(2)", "title": "Being member of unlawful assembly", "notes": "Updated punishment"},
    "143": {"bns": "189(3)", "title": "Punishment for unlawful assembly", "notes": "Updated punishment"},
    "144": {"bns": "189(4)", "title": "Joining unlawful assembly armed with deadly weapon", "notes": "Enhanced punishment"},
    "145": {"bns": "189(5)", "title": "Joining or continuing in unlawful assembly", "notes": "Updated provisions"},
    "146": {"bns": "190", "title": "Rioting", "notes": "Definition unchanged"},
    "147": {"bns": "191(2)", "title": "Punishment for rioting", "notes": "Updated punishment"},
    "148": {"bns": "191(3)", "title": "Rioting armed with deadly weapon", "notes": "Enhanced punishment"},
    "149": {"bns": "190", "title": "Every member of unlawful assembly guilty", "notes": "Principle retained"},
    "150": {"bns": "189(6)", "title": "Hiring persons to join unlawful assembly", "notes": "Updated provisions"},
    "151": {"bns": "189(7)", "title": "Knowingly harboring persons for unlawful assembly", "notes": "Updated provisions"},
    "152": {"bns": "189(8)", "title": "Assaulting or obstructing public servant", "notes": "Updated provisions"},
    "153": {"bns": "189(9)", "title": "Wantonly giving provocation with intent to cause riot", "notes": "Updated provisions"},
    "153A": {"bns": "196", "title": "Promoting enmity between groups", "notes": "Enhanced punishment"},
    "153AA": {"bns": "196(2)", "title": "Promoting enmity in place of worship", "notes": "Specific provision added in BNS"},
    "153B": {"bns": "197", "title": "Imputations prejudicial to national integration", "notes": "Updated provisions"},
    "154": {"bns": "193", "title": "Owner or occupier of land on which unlawful assembly", "notes": "Updated provisions"},
    "155": {"bns": "195", "title": "Liability of person for whose benefit riot takes place", "notes": "Updated provisions"},
    "156": {"bns": "195", "title": "Liability of agent of owner for riot", "notes": "Consolidated with 155"},
    "157": {"bns": "195", "title": "Harbouring persons hired for unlawful assembly", "notes": "Updated provisions"},
    "158": {"bns": "194", "title": "Being hired to take part in unlawful assembly", "notes": "Updated provisions"},
    "159": {"bns": "192", "title": "Affray", "notes": "Updated provisions"},
    "160": {"bns": "192", "title": "Punishment for affray", "notes": "Consolidated with 159"},
    
    # CHAPTER IX: OFFENCES BY OR RELATING TO PUBLIC SERVANTS (161-171)
    "161": {"bns": "Not directly mapped", "title": "Public servant taking gratification (Bribery)", "notes": "Now covered under Prevention of Corruption Act, 1988"},
    "162": {"bns": "Not directly mapped", "title": "Taking gratification to influence public servant", "notes": "Covered under Prevention of Corruption Act"},
    "163": {"bns": "Not directly mapped", "title": "Taking gratification for exercise of personal influence", "notes": "Covered under Prevention of Corruption Act"},
    "164": {"bns": "Not directly mapped", "title": "Punishment for abetment of above offences", "notes": "Covered under Prevention of Corruption Act"},
    "165": {"bns": "Not directly mapped", "title": "Public servant obtaining valuable thing", "notes": "Covered under Prevention of Corruption Act"},
    "166": {"bns": "198", "title": "Public servant disobeying law", "notes": "Updated provisions"},
    "166A": {"bns": "199", "title": "Public servant disobeying direction under law", "notes": "Enhanced for specific cases"},
    "166B": {"bns": "200", "title": "Punishment for non-treatment of victim", "notes": "New provision for medical care"},
    "167": {"bns": "201", "title": "Public servant framing incorrect document", "notes": "Updated provisions"},
    "168": {"bns": "202", "title": "Public servant unlawfully engaging in trade", "notes": "Community service option added"},
    "169": {"bns": "203", "title": "Public servant unlawfully buying property", "notes": "Updated provisions"},
    "170": {"bns": "204", "title": "Personating a public servant", "notes": "Enhanced punishment"},
    "171": {"bns": "205", "title": "Wearing garb of public servant with fraudulent intent", "notes": "Updated provisions"},
    
    # CHAPTER IXA: OFFENCES RELATING TO ELECTIONS (171A-171I)
    "171A": {"bns": "169", "title": "Candidate and electoral right defined", "notes": "Definition retained"},
    "171B": {"bns": "170", "title": "Bribery", "notes": "Definition updated"},
    "171C": {"bns": "171", "title": "Undue influence at elections", "notes": "Updated provisions"},
    "171D": {"bns": "172", "title": "Personation at elections", "notes": "Updated provisions"},
    "171E": {"bns": "173", "title": "Punishment for bribery", "notes": "Updated punishment"},
    "171F": {"bns": "174", "title": "Punishment for undue influence or personation", "notes": "Updated punishment"},
    "171G": {"bns": "175", "title": "False statement in connection with election", "notes": "Updated provisions"},
    "171H": {"bns": "176", "title": "Illegal payments in connection with election", "notes": "Updated provisions"},
    "171I": {"bns": "177", "title": "Failure to keep election accounts", "notes": "Updated provisions"},
    
    # CHAPTER X: CONTEMPT OF LAWFUL AUTHORITY OF PUBLIC SERVANTS (172-190)
    "172": {"bns": "179", "title": "Absconding to avoid service of summons", "notes": "Updated provisions"},
    "173": {"bns": "180", "title": "Preventing service of summons", "notes": "Updated provisions"},
    "174": {"bns": "181", "title": "Non-attendance in obedience to order", "notes": "Updated provisions"},
    "174A": {"bns": "182", "title": "Non-appearance in response to proclamation", "notes": "Updated provisions"},
    "175": {"bns": "183", "title": "Omission to produce document to public servant", "notes": "Updated provisions"},
    "176": {"bns": "184", "title": "Omission to give notice or information", "notes": "Updated provisions"},
    "177": {"bns": "185", "title": "Furnishing false information", "notes": "Updated provisions"},
    "178": {"bns": "186", "title": "Refusing oath or affirmation", "notes": "Updated provisions"},
    "179": {"bns": "187", "title": "Refusing to answer public servant", "notes": "Updated provisions"},
    "180": {"bns": "188", "title": "Refusing to sign statement", "notes": "Updated provisions"},
    "181": {"bns": "213", "title": "False statement on oath to public servant", "notes": "Repositioned in BNS"},
    "182": {"bns": "214", "title": "False information to public servant", "notes": "Enhanced punishment"},
    "183": {"bns": "215", "title": "Resistance to taking of property", "notes": "Updated provisions"},
    "184": {"bns": "216", "title": "Obstructing sale of property", "notes": "Updated provisions"},
    "185": {"bns": "217", "title": "Illegal purchase or bid for property", "notes": "Updated provisions"},
    "186": {"bns": "218", "title": "Obstructing public servant", "notes": "Updated provisions"},
    "187": {"bns": "219", "title": "Omission to assist public servant", "notes": "Updated provisions"},
    "188": {"bns": "220", "title": "Disobedience to order promulgated by public servant", "notes": "Enhanced punishment"},
    "189": {"bns": "221", "title": "Threat of injury to public servant", "notes": "Updated provisions"},
    "190": {"bns": "222", "title": "Threat of injury to induce person to refrain", "notes": "Updated provisions"},
    
    # CHAPTER XI: FALSE EVIDENCE AND OFFENCES AGAINST PUBLIC JUSTICE (191-229A)
    "191": {"bns": "223", "title": "Giving false evidence", "notes": "Definition unchanged"},
    "192": {"bns": "224", "title": "Fabricating false evidence", "notes": "Updated provisions"},
    "193": {"bns": "225", "title": "Punishment for false evidence", "notes": "Enhanced punishment"},
    "194": {"bns": "226", "title": "Giving or fabricating false evidence in judicial proceeding", "notes": "Updated provisions"},
    "195": {"bns": "227", "title": "Giving or fabricating false evidence to procure conviction", "notes": "Enhanced punishment"},
    "195A": {"bns": "228", "title": "Threatening person to give false evidence", "notes": "Updated provisions"},
    "196": {"bns": "229", "title": "Using evidence known to be false", "notes": "Updated provisions"},
    "197": {"bns": "230", "title": "Issuing or signing false certificate", "notes": "Updated provisions"},
    "198": {"bns": "231", "title": "Using as true a certificate known to be false", "notes": "Updated provisions"},
    "199": {"bns": "232", "title": "False statement made in declaration", "notes": "Updated provisions"},
    "200": {"bns": "233", "title": "Using as true such declaration", "notes": "Updated provisions"},
    "201": {"bns": "234", "title": "Causing disappearance of evidence", "notes": "Enhanced punishment"},
    "202": {"bns": "235", "title": "Intentional omission to give information", "notes": "Updated provisions"},
    "203": {"bns": "236", "title": "Giving false information respecting an offence", "notes": "Updated provisions"},
    "204": {"bns": "237", "title": "Destruction of document to prevent production", "notes": "Updated provisions"},
    "205": {"bns": "238", "title": "False personation for purpose of act or proceeding", "notes": "Updated provisions"},
    "206": {"bns": "239", "title": "Fraudulent removal or concealment of property", "notes": "Updated provisions"},
    "207": {"bns": "240", "title": "Fraudulent claim to property", "notes": "Updated provisions"},
    "208": {"bns": "241", "title": "Fraudulently suffering decree for sum not due", "notes": "Updated provisions"},
    "209": {"bns": "242", "title": "Dishonestly making false claim in Court", "notes": "Updated provisions"},
    "210": {"bns": "243", "title": "Fraudulently obtaining decree for sum not due", "notes": "Updated provisions"},
    "211": {"bns": "244", "title": "False charge of offence with intent to injure", "notes": "Enhanced punishment"},
    "212": {"bns": "245", "title": "Harbouring offender", "notes": "Updated provisions"},
    "213": {"bns": "246", "title": "Taking gift to screen offender from punishment", "notes": "Updated provisions"},
    "214": {"bns": "247", "title": "Offering gift or restoration of property", "notes": "Updated provisions"},
    "215": {"bns": "248", "title": "Taking gift to help to recover stolen property", "notes": "Updated provisions"},
    "216": {"bns": "249", "title": "Harbouring offender who has escaped", "notes": "Updated provisions"},
    "216A": {"bns": "250", "title": "Penalty for harbouring robbers or dacoits", "notes": "Enhanced punishment"},
    "216B": {"bns": "251", "title": "Definition of harbour in 212 and 216", "notes": "Clarification provided"},
    "217": {"bns": "252", "title": "Public servant disobeying direction of law", "notes": "Updated provisions"},
    "218": {"bns": "253", "title": "Public servant framing incorrect record", "notes": "Updated provisions"},
    "219": {"bns": "254", "title": "Public servant in judicial proceeding corruptly making incorrect report", "notes": "Enhanced punishment"},
    "220": {"bns": "255", "title": "Commitment for trial or confinement by person having no authority", "notes": "Updated provisions"},
    "221": {"bns": "256", "title": "Intentional omission to apprehend on part of public servant", "notes": "Updated provisions"},
    "222": {"bns": "257", "title": "Intentional omission to apprehend escapee", "notes": "Updated provisions"},
    "223": {"bns": "258", "title": "Escape from confinement or custody", "notes": "Updated provisions"},
    "224": {"bns": "259", "title": "Resistance or obstruction by person to lawful apprehension", "notes": "Updated provisions"},
    "225": {"bns": "260", "title": "Resistance or obstruction to lawful apprehension of another", "notes": "Updated provisions"},
    "225A": {"bns": "261", "title": "Omission to apprehend or sufferance of escape on part of public servant", "notes": "Updated provisions"},
    "225B": {"bns": "262", "title": "Resistance or obstruction to lawful apprehension or escape", "notes": "Updated provisions"},
    "226": {"bns": "263", "title": "Unlawful return from transportation", "notes": "Modernized for current context"},
    "227": {"bns": "264", "title": "Violation of condition of remission of punishment", "notes": "Updated provisions"},
    "228": {"bns": "265", "title": "Intentional insult or interruption to public servant", "notes": "Updated provisions"},
    "228A": {"bns": "72", "title": "Disclosure of identity of victim of certain offences", "notes": "Moved to offences against women section"},
    "229": {"bns": "266", "title": "Personation of juror or assessor", "notes": "Updated provisions"},
    "229A": {"bns": "267", "title": "Failure by person released on bail or bond to appear", "notes": "New provision in IPC, retained in BNS"},
    
    # CHAPTER XII: OFFENCES RELATING TO COIN AND GOVERNMENT STAMPS (230-263A)
    "230": {"bns": "268", "title": "Coin defined", "notes": "Definition retained"},
    "231": {"bns": "269", "title": "Counterfeiting coin", "notes": "Updated provisions"},
    "232": {"bns": "270", "title": "Counterfeiting Indian coin", "notes": "Enhanced punishment"},
    "233": {"bns": "271", "title": "Making or selling instrument for counterfeiting coin", "notes": "Updated provisions"},
    "234": {"bns": "272", "title": "Making or selling instrument for counterfeiting Indian coin", "notes": "Enhanced punishment"},
    "235": {"bns": "273", "title": "Possession of instrument for counterfeiting coin", "notes": "Updated provisions"},
    "236": {"bns": "274", "title": "Abetting in India counterfeiting out of India", "notes": "Updated provisions"},
    "237": {"bns": "275", "title": "Import or export of counterfeit coin", "notes": "Updated provisions"},
    "238": {"bns": "276", "title": "Import or export of counterfeits of Indian coin", "notes": "Enhanced punishment"},
    "239": {"bns": "277", "title": "Delivery of coin possessed with knowledge genuine", "notes": "Updated provisions"},
    "240": {"bns": "278", "title": "Delivery of Indian coin possessed with knowledge counterfeit", "notes": "Enhanced punishment"},
    "241": {"bns": "279", "title": "Delivery of coin as genuine which possessor knows counterfeit", "notes": "Updated provisions"},
    "242": {"bns": "280", "title": "Possession of counterfeit coin by person who knew it counterfeit", "notes": "Updated provisions"},
    "243": {"bns": "281", "title": "Possession of Indian coin by person who knew it counterfeit", "notes": "Enhanced punishment"},
    "244": {"bns": "282", "title": "Person employed in mint causing coin to be of different weight", "notes": "Updated provisions"},
    "245": {"bns": "283", "title": "Unlawfully taking coining instrument from mint", "notes": "Updated provisions"},
    "246": {"bns": "284", "title": "Fraudulently or dishonestly diminishing weight of coin", "notes": "Updated provisions"},
    "247": {"bns": "285", "title": "Fraudulently or dishonestly diminishing weight of Indian coin", "notes": "Enhanced punishment"},
    "248": {"bns": "286", "title": "Altering appearance of coin with intent", "notes": "Updated provisions"},
    "249": {"bns": "287", "title": "Altering appearance of Indian coin with intent", "notes": "Enhanced punishment"},
    "250": {"bns": "288", "title": "Delivery of coin possessed with knowledge altered", "notes": "Updated provisions"},
    "251": {"bns": "289", "title": "Delivery of Indian coin possessed with knowledge altered", "notes": "Enhanced punishment"},
    "252": {"bns": "290", "title": "Possession of altered coin", "notes": "Updated provisions"},
    "253": {"bns": "291", "title": "Possession of altered Indian coin", "notes": "Enhanced punishment"},
    "254": {"bns": "292", "title": "Delivery of coin as genuine which possessor knows altered", "notes": "Updated provisions"},
    "255": {"bns": "293", "title": "Counterfeiting Government stamp", "notes": "Updated provisions"},
    "256": {"bns": "294", "title": "Having possession of instrument for counterfeiting stamp", "notes": "Updated provisions"},
    "257": {"bns": "295", "title": "Making or selling instrument for counterfeiting stamp", "notes": "Updated provisions"},
    "258": {"bns": "296", "title": "Sale of counterfeit Government stamp", "notes": "Updated provisions"},
    "259": {"bns": "297", "title": "Having possession of counterfeit Government stamp", "notes": "Updated provisions"},
    "260": {"bns": "298", "title": "Using as genuine a Government stamp known to be counterfeit", "notes": "Updated provisions"},
    "261": {"bns": "299", "title": "Effacing writing from substance bearing Government stamp", "notes": "Updated provisions"},
    "262": {"bns": "300", "title": "Using Government stamp known to have been before used", "notes": "Updated provisions"},
    "263": {"bns": "301", "title": "Erasure of mark denoting that stamp has been used", "notes": "Updated provisions"},
    "263A": {"bns": "302", "title": "Prohibition of fictitious stamps", "notes": "Updated provisions"},
    
    # CHAPTER XIIA: OFFENCES RELATING TO WEIGHTS AND MEASURES (264-267)
    "264": {"bns": "336", "title": "Fraudulent use of false instrument for weighing", "notes": "Repositioned in BNS under forgery chapter"},
    "265": {"bns": "336", "title": "Fraudulent use of false weight or measure", "notes": "Consolidated with 264"},
    "266": {"bns": "336", "title": "Being in possession of false weight or measure", "notes": "Consolidated with 264"},
    "267": {"bns": "336", "title": "Making or selling false weight or measure", "notes": "Consolidated with 264"},
    
    # CHAPTER XIV: OFFENCES AFFECTING PUBLIC HEALTH, SAFETY, CONVENIENCE (268-294A)
    "268": {"bns": "270", "title": "Public nuisance", "notes": "Definition retained"},
    "269": {"bns": "271", "title": "Negligent act likely to spread infection", "notes": "Updated with modern context"},
    "270": {"bns": "272", "title": "Malignant act likely to spread infection", "notes": "Enhanced punishment post-pandemic"},
    "271": {"bns": "273", "title": "Disobedience to quarantine rule", "notes": "Updated provisions"},
    "272": {"bns": "274", "title": "Adulteration of food or drink for sale", "notes": "Enhanced punishment"},
    "273": {"bns": "275", "title": "Sale of noxious food or drink", "notes": "Updated provisions"},
    "274": {"bns": "276", "title": "Adulteration of drugs", "notes": "Enhanced punishment"},
    "275": {"bns": "277", "title": "Sale of adulterated drugs", "notes": "Updated provisions"},
    "276": {"bns": "278", "title": "Sale of drug as different drug or preparation", "notes": "Updated provisions"},
    "277": {"bns": "279", "title": "Fouling water of public spring or reservoir", "notes": "Updated provisions"},
    "278": {"bns": "280", "title": "Making atmosphere noxious to health", "notes": "Updated provisions"},
    "279": {"bns": "281", "title": "Rash driving or riding on public way", "notes": "Modernized for vehicles, enhanced punishment"},
    "280": {"bns": "282", "title": "Rash navigation of vessel", "notes": "Updated provisions"},
    "281": {"bns": "283", "title": "Exhibition of false light, mark or buoy", "notes": "Updated provisions"},
    "282": {"bns": "284", "title": "Conveying person by water for hire in unsafe vessel", "notes": "Updated provisions"},
    "283": {"bns": "285", "title": "Danger or obstruction in public way", "notes": "Updated provisions"},
    "284": {"bns": "286", "title": "Negligent conduct with respect to poisonous substance", "notes": "Updated provisions"},
    "285": {"bns": "287", "title": "Negligent conduct with respect to fire", "notes": "Updated provisions"},
    "286": {"bns": "288", "title": "Negligent conduct with respect to explosive substance", "notes": "Enhanced punishment"},
    "287": {"bns": "289", "title": "Negligent conduct with respect to machinery", "notes": "Updated provisions"},
    "288": {"bns": "290", "title": "Negligent conduct with respect to pulling down buildings", "notes": "Updated provisions"},
    "289": {"bns": "291", "title": "Negligent conduct with respect to animal", "notes": "Updated provisions"},
    "290": {"bns": "292", "title": "Punishment for public nuisance", "notes": "Updated provisions"},
    "291": {"bns": "293", "title": "Continuance of nuisance after injunction", "notes": "Updated provisions"},
    "292": {"bns": "294", "title": "Sale of obscene books", "notes": "Modernized for digital content"},
    "293": {"bns": "295", "title": "Sale of obscene objects to young person", "notes": "Enhanced protection for minors"},
    "294": {"bns": "296", "title": "Obscene acts and songs", "notes": "Updated provisions"},
    "294A": {"bns": "297", "title": "Keeping lottery office", "notes": "Updated provisions"},
    
    # CHAPTER XV: OFFENCES RELATING TO RELIGION (295-298)
    "295": {"bns": "298", "title": "Injuring or defiling place of worship", "notes": "Updated provisions"},
    "295A": {"bns": "299", "title": "Malicious acts to outrage religious feelings", "notes": "Updated provisions"},
    "296": {"bns": "300", "title": "Disturbing religious assembly", "notes": "Updated provisions"},
    "297": {"bns": "301", "title": "Trespassing on burial places", "notes": "Updated provisions"},
    "298": {"bns": "302", "title": "Uttering words to wound religious feelings", "notes": "Updated provisions"},
    
    # CHAPTER XVI: OFFENCES AFFECTING HUMAN BODY - LIFE (299-311)
    "299": {"bns": "100", "title": "Culpable homicide", "notes": "Definition remains similar"},
    "300": {"bns": "101", "title": "Murder", "notes": "Definition largely unchanged"},
    "301": {"bns": "102", "title": "Culpable homicide by causing death of person other than intended", "notes": "Updated provisions"},
    "302": {"bns": "103", "title": "Punishment for murder", "notes": "Enhanced punishment provisions"},
    "303": {"bns": "104", "title": "Punishment for murder by life convict", "notes": "Retained with modifications"},
    "304": {"bns": "105", "title": "Punishment for culpable homicide not amounting to murder", "notes": "Updated sentencing"},
    "304A": {"bns": "106", "title": "Causing death by negligence", "notes": "New provisions for medical practitioners"},
    "304B": {"bns": "80", "title": "Dowry death", "notes": "Moved to offences against women"},
    "305": {"bns": "107", "title": "Abetment of suicide of child or insane person", "notes": "Enhanced punishment"},
    "306": {"bns": "108", "title": "Abetment of suicide", "notes": "Updated provisions"},
    "307": {"bns": "109", "title": "Attempt to murder", "notes": "Enhanced punishment"},
    "308": {"bns": "110", "title": "Attempt to commit culpable homicide", "notes": "Updated provisions"},
    "309": {"bns": "Repealed", "title": "Attempt to commit suicide", "notes": "Decriminalized - provision repealed"},
    "310": {"bns": "111", "title": "Thug", "notes": "Definition retained"},
    "311": {"bns": "111", "title": "Punishment for thuggee", "notes": "Consolidated with 310"},
    
    # CHAPTER XVI: OFFENCES AFFECTING HUMAN BODY - HURT (312-338)
    "312": {"bns": "88", "title": "Causing miscarriage", "notes": "Moved to offences against women"},
    "313": {"bns": "89", "title": "Causing miscarriage without woman's consent", "notes": "Moved to offences against women"},
    "314": {"bns": "90", "title": "Death caused by act done with intent to cause miscarriage", "notes": "Moved to offences against women"},
    "315": {"bns": "91", "title": "Act done with intent to prevent child being born alive", "notes": "Moved to offences against women"},
    "316": {"bns": "92", "title": "Causing death of quick unborn child", "notes": "Moved to offences against women"},
    "317": {"bns": "93", "title": "Exposure and abandonment of child", "notes": "Moved to offences against children"},
    "318": {"bns": "94", "title": "Concealment of birth by secret disposal of dead body", "notes": "Updated provisions"},
    "319": {"bns": "114", "title": "Hurt", "notes": "Definition unchanged"},
    "320": {"bns": "116", "title": "Grievous hurt", "notes": "Same categories maintained"},
    "321": {"bns": "115", "title": "Voluntarily causing hurt", "notes": "Minor changes in punishment"},
    "322": {"bns": "117", "title": "Voluntarily causing grievous hurt", "notes": "Updated provisions"},
    "323": {"bns": "115(2)", "title": "Punishment for voluntarily causing hurt", "notes": "Now under section 115"},
    "324": {"bns": "117(2)", "title": "Voluntarily causing hurt by dangerous weapons", "notes": "Consolidated"},
    "325": {"bns": "117(2)", "title": "Punishment for voluntarily causing grievous hurt", "notes": "Updated"},
    "326": {"bns": "118", "title": "Voluntarily causing grievous hurt by dangerous weapons", "notes": "Enhanced punishments"},
    "326A": {"bns": "124", "title": "Voluntarily causing grievous hurt by use of acid", "notes": "Retained with modifications"},
    "326B": {"bns": "124(2)", "title": "Voluntarily throwing acid", "notes": "Now under section 124"},
    "327": {"bns": "119", "title": "Voluntarily causing hurt to extort property", "notes": "Updated provisions"},
    "328": {"bns": "120", "title": "Causing hurt by means of poison with intent to commit offence", "notes": "Updated provisions"},
    "329": {"bns": "121", "title": "Voluntarily causing grievous hurt to extort property", "notes": "Enhanced punishment"},
    "330": {"bns": "122", "title": "Voluntarily causing hurt to extort confession", "notes": "Updated provisions"},
    "331": {"bns": "123", "title": "Voluntarily causing grievous hurt to extort confession", "notes": "Enhanced punishment"},
    "332": {"bns": "132", "title": "Voluntarily causing hurt to deter public servant", "notes": "Updated provisions"},
    "333": {"bns": "133", "title": "Voluntarily causing grievous hurt to deter public servant", "notes": "Enhanced punishment"},
    "334": {"bns": "125", "title": "Voluntarily causing hurt on provocation", "notes": "Updated provisions"},
    "335": {"bns": "126", "title": "Voluntarily causing grievous hurt on provocation", "notes": "Updated provisions"},
    "336": {"bns": "134", "title": "Act endangering life or personal safety of others", "notes": "Updated provisions"},
    "337": {"bns": "135", "title": "Causing hurt by act endangering life", "notes": "Updated provisions"},
    "338": {"bns": "136", "title": "Causing grievous hurt by act endangering life", "notes": "Enhanced punishment"},
    
    # CHAPTER XVI: WRONGFUL RESTRAINT AND CONFINEMENT (339-348)
    "339": {"bns": "126", "title": "Wrongful restraint", "notes": "Definition similar"},
    "340": {"bns": "126(2)", "title": "Wrongful confinement", "notes": "Definition retained"},
    "341": {"bns": "126(2)", "title": "Punishment for wrongful restraint", "notes": "Consolidated"},
    "342": {"bns": "127", "title": "Punishment for wrongful confinement", "notes": "Updated provisions"},
    "343": {"bns": "127(2)", "title": "Wrongful confinement for three or more days", "notes": "Enhanced punishment"},
    "344": {"bns": "127(3)", "title": "Wrongful confinement for ten or more days", "notes": "Enhanced punishment"},
    "345": {"bns": "127(4)", "title": "Wrongful confinement of person for whose liberation writ issued", "notes": "Updated provisions"},
    "346": {"bns": "128", "title": "Wrongful confinement in secret", "notes": "Enhanced punishment"},
    "347": {"bns": "129", "title": "Wrongful confinement to extort property", "notes": "Updated provisions"},
    "348": {"bns": "130", "title": "Wrongful confinement to extort confession", "notes": "Updated provisions"},
    
    # CHAPTER XVI: CRIMINAL FORCE AND ASSAULT (349-358)
    "349": {"bns": "128", "title": "Force", "notes": "Definition retained"},
    "350": {"bns": "128", "title": "Criminal force", "notes": "Definition unchanged"},
    "351": {"bns": "129", "title": "Assault", "notes": "Definition similar"},
    "352": {"bns": "131", "title": "Punishment for assault or criminal force", "notes": "Updated provisions"},
    "353": {"bns": "132", "title": "Assault to deter public servant from duty", "notes": "Enhanced punishment"},
    "354": {"bns": "74", "title": "Assault or criminal force to woman with intent to outrage modesty", "notes": "Moved to offences against women"},
    "354A": {"bns": "75", "title": "Sexual harassment", "notes": "Retained under women offences"},
    "354B": {"bns": "76", "title": "Assault with intent to disrobe", "notes": "Retained under women offences"},
    "354C": {"bns": "77", "title": "Voyeurism", "notes": "Retained with modifications"},
    "354D": {"bns": "78", "title": "Stalking", "notes": "Retained under women offences"},
    "355": {"bns": "131(2)", "title": "Assault or criminal force with intent to dishonor", "notes": "Updated provisions"},
    "356": {"bns": "131(3)", "title": "Assault or criminal force in attempt to commit theft", "notes": "Updated provisions"},
    "357": {"bns": "131(4)", "title": "Assault or criminal force in attempting wrongful confinement", "notes": "Updated provisions"},
    "358": {"bns": "131(5)", "title": "Assault or criminal force on grave provocation", "notes": "Updated provisions"},
    
    # CHAPTER XVII: KIDNAPPING AND ABDUCTION (359-374)
    "359": {"bns": "137", "title": "Kidnapping", "notes": "Definition largely same"},
    "360": {"bns": "137(1)(a)", "title": "Kidnapping from India", "notes": "Consolidated"},
    "361": {"bns": "137(1)(b)", "title": "Kidnapping from lawful guardianship", "notes": "Consolidated"},
    "362": {"bns": "138", "title": "Abduction", "notes": "Definition unchanged"},
    "363": {"bns": "137(2)", "title": "Punishment for kidnapping", "notes": "Updated punishment"},
    "363A": {"bns": "139", "title": "Kidnapping or maiming minor for begging", "notes": "Enhanced punishment"},
    "363B": {"bns": "95", "title": "Importation of girl from foreign country", "notes": "Gender neutral, moved to trafficking"},
    "364": {"bns": "140", "title": "Kidnapping for murder", "notes": "Updated provisions"},
    "364A": {"bns": "140(2)", "title": "Kidnapping for ransom", "notes": "Enhanced punishment - death penalty possible"},
    "365": {"bns": "140(3)", "title": "Kidnapping with intent to secretly confine", "notes": "Updated provisions"},
    "366": {"bns": "87", "title": "Kidnapping woman to compel marriage", "notes": "Moved to marriage offences"},
    "366A": {"bns": "96", "title": "Procuration of minor girl", "notes": "Updated provisions"},
    "366B": {"bns": "141", "title": "Importation of girl from foreign country", "notes": "Gender neutral provisions"},
    "367": {"bns": "142", "title": "Kidnapping to subject to grievous hurt", "notes": "Consolidated"},
    "368": {"bns": "143", "title": "Wrongfully concealing kidnapped person", "notes": "Now trafficking provisions"},
    "369": {"bns": "143", "title": "Kidnapping to subject to slavery", "notes": "Consolidated with trafficking"},
    "370": {"bns": "143", "title": "Trafficking of person", "notes": "Comprehensive trafficking law"},
    "370A": {"bns": "144", "title": "Exploitation of trafficked person", "notes": "New provisions"},
    "371": {"bns": "145", "title": "Habitual dealing in slaves", "notes": "Updated provisions"},
    "372": {"bns": "96", "title": "Selling minor for purposes of prostitution", "notes": "Consolidated with procuration"},
    "373": {"bns": "96", "title": "Buying minor for purposes of prostitution", "notes": "Consolidated with procuration"},
    "374": {"bns": "146", "title": "Unlawful compulsory labour", "notes": "Updated provisions"},
    
    # CHAPTER XVII: SEXUAL OFFENCES (375-377)
    "375": {"bns": "63", "title": "Rape", "notes": "Expanded definition"},
    "376": {"bns": "64", "title": "Punishment for rape", "notes": "Enhanced punishments - minimum 10 years"},
    "376A": {"bns": "66", "title": "Punishment causing death or vegetative state", "notes": "Specific provision - life/death penalty"},
    "376AB": {"bns": "65", "title": "Punishment for rape of woman under 16", "notes": "Age-specific provisions - minimum 20 years"},
    "376B": {"bns": "67", "title": "Sexual intercourse by husband during separation", "notes": "Retained"},
    "376C": {"bns": "68", "title": "Sexual intercourse by person in authority", "notes": "Expanded scope"},
    "376D": {"bns": "70", "title": "Gang rape", "notes": "Enhanced punishment - minimum 20 years"},
    "376E": {"bns": "71", "title": "Repeat offenders", "notes": "Life imprisonment or death penalty"},
    "377": {"bns": "69", "title": "Unnatural offences", "notes": "Partially read down by Supreme Court, retained for non-consensual acts"},
    
    # CHAPTER XVII: THEFT (378-382)
    "378": {"bns": "303", "title": "Theft", "notes": "Definition unchanged"},
    "379": {"bns": "303(2)", "title": "Punishment for theft", "notes": "Updated punishment, community service option"},
    "380": {"bns": "305", "title": "Theft in dwelling house", "notes": "Enhanced punishment"},
    "381": {"bns": "306", "title": "Theft by clerk or servant", "notes": "Updated provisions"},
    "382": {"bns": "307", "title": "Theft after preparation for causing harm", "notes": "Enhanced punishment"},
    
    # CHAPTER XVII: EXTORTION (383-389)
    "383": {"bns": "308", "title": "Extortion", "notes": "Definition similar"},
    "384": {"bns": "308(2)", "title": "Punishment for extortion", "notes": "Updated punishment"},
    "385": {"bns": "308(3)", "title": "Putting person in fear of injury to commit extortion", "notes": "Consolidated"},
    "386": {"bns": "308(4)", "title": "Extortion by putting in fear of death", "notes": "Enhanced punishment"},
    "387": {"bns": "308(5)", "title": "Putting person in fear of death to commit extortion", "notes": "Enhanced punishment"},
    "388": {"bns": "308(6)", "title": "Extortion by threat of accusation of offence", "notes": "Updated provisions"},
    "389": {"bns": "308(7)", "title": "Putting person in fear of accusation to commit extortion", "notes": "Updated provisions"},
    
    # CHAPTER XVII: ROBBERY AND DACOITY (390-402)
    "390": {"bns": "309", "title": "Robbery", "notes": "Definition unchanged"},
    "391": {"bns": "309(2)", "title": "Dacoity", "notes": "Definition unchanged - 5 or more persons"},
    "392": {"bns": "309(4)", "title": "Punishment for robbery", "notes": "Enhanced punishment"},
    "393": {"bns": "309(5)", "title": "Attempt to commit robbery", "notes": "Updated provisions"},
    "394": {"bns": "309(6)", "title": "Voluntarily causing hurt in committing robbery", "notes": "Enhanced punishment"},
    "395": {"bns": "310", "title": "Punishment for dacoity", "notes": "Life imprisonment provisions"},
    "396": {"bns": "310(3)", "title": "Dacoity with murder", "notes": "Death penalty or life imprisonment"},
    "397": {"bns": "311", "title": "Robbery with attempt to cause death", "notes": "Enhanced punishment"},
    "398": {"bns": "312", "title": "Attempt to commit robbery when armed", "notes": "Updated provisions"},
    "399": {"bns": "310(4)", "title": "Making preparation to commit dacoity", "notes": "Updated provisions"},
    "400": {"bns": "310(5)", "title": "Punishment for belonging to gang of dacoits", "notes": "Enhanced punishment"},
    "401": {"bns": "310(6)", "title": "Punishment for belonging to gang of thieves", "notes": "Updated provisions"},
    "402": {"bns": "310(7)", "title": "Assembling for purpose of committing dacoity", "notes": "Updated provisions"},
    
    # CHAPTER XVII: CRIMINAL MISAPPROPRIATION OF PROPERTY (403-404)
    "403": {"bns": "314", "title": "Dishonest misappropriation of property", "notes": "Updated punishment"},
    "404": {"bns": "315", "title": "Dishonest misappropriation by deceased person's property", "notes": "Updated provisions"},
    
    # CHAPTER XVII: CRIMINAL BREACH OF TRUST (405-409)
    "405": {"bns": "316", "title": "Criminal breach of trust", "notes": "Definition unchanged"},
    "406": {"bns": "316(2)", "title": "Punishment for criminal breach of trust", "notes": "Enhanced punishment"},
    "407": {"bns": "316(3)", "title": "Criminal breach of trust by carrier", "notes": "Updated provisions"},
    "408": {"bns": "316(4)", "title": "Criminal breach of trust by clerk or servant", "notes": "Enhanced punishment"},
    "409": {"bns": "316(5)", "title": "Criminal breach of trust by public servant", "notes": "Life imprisonment possible"},
    
    # CHAPTER XVII: RECEIVING STOLEN PROPERTY (410-414)
    "410": {"bns": "317", "title": "Stolen property", "notes": "Definition similar"},
    "411": {"bns": "317(2)", "title": "Dishonestly receiving stolen property", "notes": "Updated punishment"},
    "412": {"bns": "317(3)", "title": "Dishonestly receiving property stolen in dacoity", "notes": "Enhanced punishment"},
    "413": {"bns": "317(4)", "title": "Habitually dealing in stolen property", "notes": "Life imprisonment possible"},
    "414": {"bns": "317(5)", "title": "Assisting in concealment of stolen property", "notes": "Updated provisions"},
    
    # CHAPTER XVII: CHEATING (415-420)
    "415": {"bns": "318", "title": "Cheating", "notes": "Definition expanded for digital frauds"},
    "416": {"bns": "319", "title": "Cheating by personation", "notes": "Updated provisions"},
    "417": {"bns": "318(2)", "title": "Punishment for cheating", "notes": "Updated punishment"},
    "418": {"bns": "318(3)", "title": "Cheating with knowledge that wrongful loss may ensue", "notes": "Consolidated"},
    "419": {"bns": "319(2)", "title": "Punishment for cheating by personation", "notes": "Enhanced punishment"},
    "420": {"bns": "318(4)", "title": "Cheating and dishonestly inducing delivery of property", "notes": "Enhanced punishment, includes digital property"},
    
    # CHAPTER XVII: FRAUDULENT DEEDS AND DISPOSITIONS OF PROPERTY (421-424)
    "421": {"bns": "320", "title": "Dishonest or fraudulent removal or concealment of property", "notes": "Updated provisions"},
    "422": {"bns": "321", "title": "Dishonestly or fraudulently preventing debt being available", "notes": "Updated provisions"},
    "423": {"bns": "322", "title": "Dishonest or fraudulent execution of deed of transfer", "notes": "Updated provisions"},
    "424": {"bns": "323", "title": "Dishonest or fraudulent removal or concealment of property", "notes": "Updated provisions"},
    
    # CHAPTER XVII: MISCHIEF (425-440)
    "425": {"bns": "324", "title": "Mischief", "notes": "Definition unchanged"},
    "426": {"bns": "324(2)", "title": "Punishment for mischief", "notes": "Updated punishment"},
    "427": {"bns": "324(3)", "title": "Mischief causing damage to amount of fifty rupees", "notes": "Amount updated for inflation"},
    "428": {"bns": "325", "title": "Mischief by killing or maiming animal", "notes": "Enhanced punishment"},
    "429": {"bns": "325", "title": "Mischief by killing or maiming cattle", "notes": "Consolidated with 428"},
    "430": {"bns": "326(a)", "title": "Mischief by injury to irrigation works", "notes": "Updated provisions"},
    "431": {"bns": "326(b)", "title": "Mischief by injury to public road", "notes": "Updated provisions"},
    "432": {"bns": "326(c)", "title": "Mischief by causing inundation", "notes": "Updated provisions"},
    "433": {"bns": "326(d)", "title": "Mischief by destroying or moving lighthouse", "notes": "Updated provisions"},
    "434": {"bns": "326(e)", "title": "Mischief by destroying or moving landmark", "notes": "Updated provisions"},
    "435": {"bns": "326(f)", "title": "Mischief by fire or explosive substance", "notes": "Enhanced punishment"},
    "436": {"bns": "326(g)", "title": "Mischief by fire on dwelling house", "notes": "Life imprisonment possible"},
    "437": {"bns": "327", "title": "Mischief with intent to destroy or make unsafe decked vessel", "notes": "Updated provisions"},
    "438": {"bns": "327", "title": "Mischief to vessel of twenty tons burden", "notes": "Consolidated with 437"},
    "439": {"bns": "328", "title": "Mischief by destroying or moving any land-mark", "notes": "Updated provisions"},
    "440": {"bns": "328", "title": "Mischief committed after preparation", "notes": "Consolidated"},
    
    # CHAPTER XVII: CRIMINAL TRESPASS (441-462)
    "441": {"bns": "329", "title": "Criminal trespass", "notes": "Definition unchanged"},
    "442": {"bns": "329(2)", "title": "House-trespass", "notes": "Definition similar"},
    "443": {"bns": "330", "title": "Lurking house-trespass", "notes": "Updated provisions"},
    "444": {"bns": "331", "title": "Lurking house-trespass by night", "notes": "Enhanced punishment"},
    "445": {"bns": "330(2)", "title": "House-breaking", "notes": "Definition updated"},
    "446": {"bns": "331", "title": "House-breaking by night", "notes": "Enhanced punishment"},
    "447": {"bns": "329(3)", "title": "Punishment for criminal trespass", "notes": "Updated punishment"},
    "448": {"bns": "329(4)", "title": "Punishment for house-trespass", "notes": "Updated punishment"},
    "449": {"bns": "332(a)", "title": "House-trespass to commit offence punishable with death", "notes": "Life imprisonment possible"},
    "450": {"bns": "332(b)", "title": "House-trespass to commit offence punishable with life", "notes": "Enhanced punishment"},
    "451": {"bns": "332(c)", "title": "House-trespass to commit offence punishable with imprisonment", "notes": "Updated provisions"},
    "452": {"bns": "333", "title": "House-trespass after preparation for hurt", "notes": "Enhanced punishment"},
    "453": {"bns": "331", "title": "Punishment for lurking house-trespass", "notes": "Updated punishment"},
    "454": {"bns": "331(3)", "title": "Lurking house-trespass to commit offence", "notes": "Enhanced punishment"},
    "455": {"bns": "331(5)", "title": "Lurking house-trespass after preparation for hurt", "notes": "Enhanced punishment"},
    "456": {"bns": "331(2)", "title": "Lurking house-trespass by night", "notes": "Enhanced punishment"},
    "457": {"bns": "331(4)", "title": "Lurking house-trespass by night to commit offence", "notes": "Enhanced punishment"},
    "458": {"bns": "331(6)", "title": "Lurking house-trespass by night after preparation for hurt", "notes": "Enhanced punishment"},
    "459": {"bns": "331(7)", "title": "Grievous hurt caused while committing lurking house-trespass", "notes": "Life imprisonment possible"},
    "460": {"bns": "331(8)", "title": "Death or grievous hurt in lurking house-trespass by night", "notes": "Life imprisonment/death penalty"},
    "461": {"bns": "334", "title": "Dishonestly breaking open receptacle", "notes": "Updated provisions"},
    "462": {"bns": "335", "title": "Punishment for dishonestly breaking open receptacle", "notes": "Updated punishment"},
    
    # CHAPTER XVIII: FORGERY (463-489E)
    "463": {"bns": "336", "title": "Forgery", "notes": "Definition expanded to include electronic records"},
    "464": {"bns": "335", "title": "Making a false document", "notes": "Includes electronic records"},
    "465": {"bns": "336(2)", "title": "Punishment for forgery", "notes": "Updated punishment"},
    "466": {"bns": "337", "title": "Forgery of record of Court or public register", "notes": "Enhanced punishment, includes Aadhaar"},
    "467": {"bns": "338", "title": "Forgery of valuable security, will", "notes": "Life imprisonment possible"},
    "468": {"bns": "336(3)", "title": "Forgery for purpose of cheating", "notes": "Enhanced punishment"},
    "469": {"bns": "336(4)", "title": "Forgery for purpose of harming reputation", "notes": "Updated provisions"},
    "470": {"bns": "340", "title": "Forged document", "notes": "Includes electronic records"},
    "471": {"bns": "340(2)", "title": "Using as genuine a forged document", "notes": "Updated punishment"},
    "472": {"bns": "341", "title": "Making or possessing counterfeit seal", "notes": "Enhanced punishment"},
    "473": {"bns": "341(2)", "title": "Making or possessing counterfeit seal (Indian coin)", "notes": "Updated provisions"},
    "474": {"bns": "342", "title": "Having possession of document knowing it to be forged", "notes": "Updated provisions"},
    "475": {"bns": "342", "title": "Counterfeiting device or mark", "notes": "Includes electronic signatures"},
    "476": {"bns": "342(2)", "title": "Counterfeiting device (other documents)", "notes": "Updated provisions"},
    "477": {"bns": "338", "title": "Fraudulent cancellation or destruction of will", "notes": "Consolidated"},
    "477A": {"bns": "338", "title": "Falsification of accounts", "notes": "Enhanced for corporate frauds"},
    "478": {"bns": "343", "title": "Trade mark", "notes": "Definition retained"},
    "479": {"bns": "344", "title": "Property mark", "notes": "Definition retained"},
    "480": {"bns": "345", "title": "Using a false trade mark", "notes": "Updated provisions"},
    "481": {"bns": "346", "title": "Using a false property mark", "notes": "Updated provisions"},
    "482": {"bns": "347", "title": "Punishment for using false trade mark", "notes": "Updated punishment"},
    "483": {"bns": "348", "title": "Counterfeiting a trade mark", "notes": "Updated provisions"},
    "484": {"bns": "349", "title": "Counterfeiting a property mark", "notes": "Updated provisions"},
    "485": {"bns": "350", "title": "Making or possession of instrument for counterfeiting trade mark", "notes": "Updated provisions"},
    "486": {"bns": "350", "title": "Selling goods marked with counterfeit trade mark", "notes": "Consolidated"},
    "487": {"bns": "350", "title": "Making false mark on receptacle", "notes": "Consolidated"},
    "488": {"bns": "350", "title": "Punishment for making use of false mark", "notes": "Consolidated"},
    "489": {"bns": "350", "title": "Tampering with property mark", "notes": "Consolidated"},
    "489A": {"bns": "336", "title": "Counterfeiting currency notes or bank notes", "notes": "Enhanced punishment for currency crimes"},
    "489B": {"bns": "336", "title": "Using as genuine forged or counterfeit currency", "notes": "Consolidated"},
    "489C": {"bns": "336", "title": "Possession of forged or counterfeit currency notes", "notes": "Consolidated"},
    "489D": {"bns": "336", "title": "Making or possessing instruments for counterfeiting currency", "notes": "Consolidated"},
    "489E": {"bns": "336", "title": "Making or using documents resembling currency", "notes": "Consolidated"},
    
    # CHAPTER XX: OFFENCES RELATING TO MARRIAGE (493-498A)
    "493": {"bns": "81", "title": "Cohabitation caused by man deceitfully inducing belief of lawful marriage", "notes": "Updated provisions"},
    "494": {"bns": "82", "title": "Marrying again during lifetime of husband or wife", "notes": "Bigamy provisions retained"},
    "495": {"bns": "83", "title": "Same offence with concealment of former marriage", "notes": "Enhanced punishment"},
    "496": {"bns": "84", "title": "Marriage ceremony fraudulently gone through", "notes": "Updated provisions"},
    "497": {"bns": "Repealed", "title": "Adultery", "notes": "Struck down by Supreme Court in 2018"},
    "498": {"bns": "85", "title": "Enticing or taking away or detaining married woman", "notes": "Updated provisions"},
    "498A": {"bns": "86", "title": "Husband or relative of husband subjecting woman to cruelty", "notes": "Dowry harassment - retained with enhancements"},
    
    # CHAPTER XXI: DEFAMATION (499-502)
    "499": {"bns": "356", "title": "Defamation", "notes": "Definition expanded, community service option"},
    "500": {"bns": "356(2)", "title": "Punishment for defamation", "notes": "Updated, community service option"},
    "501": {"bns": "356(3)", "title": "Printing or engraving matter known to be defamatory", "notes": "Consolidated"},
    "502": {"bns": "356(4)", "title": "Sale of printed matter containing defamatory matter", "notes": "Consolidated"},
    
    # CHAPTER XXII: CRIMINAL INTIMIDATION, INSULT AND ANNOYANCE (503-510)
    "503": {"bns": "351", "title": "Criminal intimidation", "notes": "Definition unchanged"},
    "504": {"bns": "352", "title": "Intentional insult with intent to provoke breach of peace", "notes": "Updated provisions"},
    "505": {"bns": "353", "title": "Statements conducing to public mischief", "notes": "Includes electronic means, fake news"},
    "506": {"bns": "351(2)", "title": "Punishment for criminal intimidation", "notes": "Updated punishment"},
    "507": {"bns": "351(4)", "title": "Criminal intimidation by anonymous communication", "notes": "Consolidated, covers digital threats"},
    "508": {"bns": "354", "title": "Act caused by inducing person to believe Divine displeasure", "notes": "Updated provisions"},
    "509": {"bns": "79", "title": "Word, gesture or act intended to insult modesty of woman", "notes": "Moved to offences against women"},
    "510": {"bns": "355", "title": "Misconduct in public by drunken person", "notes": "Community service option"},
    
    # CHAPTER XXIII: ATTEMPTS TO COMMIT OFFENCES (511)
    "511": {"bns": "62", "title": "Punishment for attempting to commit offences", "notes": "General provision for attempts - enhanced scope"},
}

# BNS to IPC reverse mapping
BNS_TO_IPC_MAPPING = {}
for ipc, data in IPC_TO_BNS_MAPPING.items():
    bns = data["bns"]
    if bns not in BNS_TO_IPC_MAPPING:
        BNS_TO_IPC_MAPPING[bns] = []
    BNS_TO_IPC_MAPPING[bns].append({
        "ipc": ipc,
        "title": data["title"],
        "notes": data["notes"]
    })

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/convert', methods=['POST'])
def convert():
    data = request.json
    section = data.get('section', '').strip()
    conversion_type = data.get('type', 'ipc_to_bns')
    
    if not section:
        return jsonify({'error': 'Please enter a section number'}), 400
    
    if conversion_type == 'ipc_to_bns':
        if section in IPC_TO_BNS_MAPPING:
            result = IPC_TO_BNS_MAPPING[section]
            return jsonify({
                'success': True,
                'input': f'IPC {section}',
                'output': f'BNS {result["bns"]}',
                'title': result['title'],
                'notes': result['notes']
            })
        else:
            return jsonify({
                'success': False,
                'message': f'IPC Section {section} mapping not found. It may have been repealed, restructured, or covered under special legislation.'
            })
    else:  # bns_to_ipc
        if section in BNS_TO_IPC_MAPPING:
            results = BNS_TO_IPC_MAPPING[section]
            if len(results) == 1:
                result = results[0]
                return jsonify({
                    'success': True,
                    'input': f'BNS {section}',
                    'output': f'IPC {result["ipc"]}',
                    'title': result['title'],
                    'notes': result['notes']
                })
            else:
                # Multiple IPC sections map to this BNS section
                ipc_sections = [r['ipc'] for r in results]
                return jsonify({
                    'success': True,
                    'input': f'BNS {section}',
                    'output': f'IPC {", ".join(ipc_sections)}',
                    'title': results[0]['title'],
                    'notes': f'This BNS section consolidates multiple IPC sections. {results[0]["notes"]}'
                })
        else:
            return jsonify({
                'success': False,
                'message': f'BNS Section {section} mapping not found. This may be a new provision not present in IPC.'
            })

@app.route('/api/search', methods=['GET'])
def search():
    query = request.args.get('q', '').lower().strip()
    search_type = request.args.get('type', 'both')
    
    if not query or len(query) < 2:
        return jsonify({'results': []})
    
    results = []
    
    if search_type in ['ipc', 'both']:
        for ipc, data in IPC_TO_BNS_MAPPING.items():
            if (query in ipc.lower() or 
                query in data['title'].lower() or 
                query in data['bns'].lower()):
                results.append({
                    'type': 'IPC',
                    'section': ipc,
                    'bns': data['bns'],
                    'title': data['title']
                })
    
    if search_type in ['bns', 'both']:
        for bns, ipc_list in BNS_TO_IPC_MAPPING.items():
            if query in bns.lower() or any(query in item['title'].lower() for item in ipc_list):
                results.append({
                    'type': 'BNS',
                    'section': bns,
                    'ipc': ', '.join([item['ipc'] for item in ipc_list]),
                    'title': ipc_list[0]['title']
                })
    
    return jsonify({'results': results[:10]})  # Limit to 10 results

@app.route('/api/generate-fir-pdf', methods=['POST'])
def generate_fir_pdf():
    """Generate FIR PDF document"""
    data = request.json
    
    # Create PDF in memory
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.5*inch, bottomMargin=0.5*inch)
    
    # Container for PDF elements
    elements = []
    
    # Styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=colors.HexColor('#1a1f2e'),
        spaceAfter=12,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#2d3748'),
        spaceAfter=10,
        spaceBefore=10,
        fontName='Helvetica-Bold'
    )
    
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=11,
        textColor=colors.HexColor('#1a1f2e'),
        spaceAfter=6,
        leading=14
    )
    
    label_style = ParagraphStyle(
        'LabelStyle',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#4a5568'),
        fontName='Helvetica-Bold'
    )
    
    # Title
    elements.append(Paragraph("FIRST INFORMATION REPORT (FIR)", title_style))
    elements.append(Paragraph(f"Under Bharatiya Nagarik Suraksha Sanhita, 2023", normal_style))
    elements.append(Spacer(1, 0.3*inch))
    
    # FIR Details Table
    fir_details = [
        ['FIR No:', data.get('fir_number', 'N/A'), 'Date:', data.get('date', 'N/A')],
        ['Police Station:', data.get('police_station', 'N/A'), 'District:', data.get('district', 'N/A')],
    ]
    
    fir_table = Table(fir_details, colWidths=[1.5*inch, 2.5*inch, 1.2*inch, 2.3*inch])
    fir_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f5f3ed')),
        ('BACKGROUND', (2, 0), (2, -1), colors.HexColor('#f5f3ed')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#1a1f2e')),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (2, 0), (2, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e0'))
    ]))
    elements.append(fir_table)
    elements.append(Spacer(1, 0.2*inch))
    
    # Complainant Details
    elements.append(Paragraph("COMPLAINANT DETAILS", heading_style))
    complainant_data = [
        ['Name:', data.get('complainant_name', 'N/A')],
        ['Address:', data.get('complainant_address', 'N/A')],
        ['Phone:', data.get('complainant_phone', 'N/A')]
    ]
    
    complainant_table = Table(complainant_data, colWidths=[1.5*inch, 5.5*inch])
    complainant_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f5f3ed')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#1a1f2e')),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e0'))
    ]))
    elements.append(complainant_table)
    elements.append(Spacer(1, 0.2*inch))
    
    # Accused Details
    elements.append(Paragraph("ACCUSED DETAILS", heading_style))
    accused_data = [
        ['Name:', data.get('accused_name', 'N/A')],
        ['Address:', data.get('accused_address', 'N/A')]
    ]
    
    accused_table = Table(accused_data, colWidths=[1.5*inch, 5.5*inch])
    accused_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f5f3ed')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#1a1f2e')),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e0'))
    ]))
    elements.append(accused_table)
    elements.append(Spacer(1, 0.2*inch))
    
    # Incident Details
    elements.append(Paragraph("INCIDENT DETAILS", heading_style))
    incident_data = [
        ['Date of Incident:', data.get('incident_date', 'N/A')],
        ['Time of Incident:', data.get('incident_time', 'N/A')],
        ['Place of Incident:', data.get('incident_place', 'N/A')]
    ]
    
    incident_table = Table(incident_data, colWidths=[1.5*inch, 5.5*inch])
    incident_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f5f3ed')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#1a1f2e')),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e0'))
    ]))
    elements.append(incident_table)
    elements.append(Spacer(1, 0.2*inch))
    
    # Description
    elements.append(Paragraph("DESCRIPTION OF INCIDENT", heading_style))
    description_text = data.get('description', 'No description provided')
    elements.append(Paragraph(description_text, normal_style))
    elements.append(Spacer(1, 0.2*inch))
    
    # Sections Applied
    elements.append(Paragraph("SECTIONS APPLIED", heading_style))
    
    # IPC Sections
    ipc_sections = data.get('ipc_sections', [])
    if ipc_sections:
        elements.append(Paragraph("<b>IPC Sections (Indian Penal Code, 1860):</b>", label_style))
        for section in ipc_sections:
            section_text = f"• Section {section['section']}: {section['title']}"
            elements.append(Paragraph(section_text, normal_style))
        elements.append(Spacer(1, 0.1*inch))
    
    # BNS Sections
    bns_sections = data.get('bns_sections', [])
    if bns_sections:
        elements.append(Paragraph("<b>BNS Sections (Bharatiya Nyaya Sanhita, 2023):</b>", label_style))
        for section in bns_sections:
            section_text = f"• Section {section['section']}: {section['title']}"
            elements.append(Paragraph(section_text, normal_style))
    
    elements.append(Spacer(1, 0.4*inch))
    
    # Footer
    footer_data = [
        ['', '', ''],
        ['_________________', '_________________', '_________________'],
        ['Complainant Signature', 'Recording Officer', 'Station House Officer']
    ]
    
    footer_table = Table(footer_data, colWidths=[2.3*inch, 2.3*inch, 2.3*inch])
    footer_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#4a5568')),
        ('TOPPADDING', (0, 1), (-1, 1), 20),
    ]))
    elements.append(footer_table)
    
    # Build PDF
    doc.build(elements)
    
    # Return PDF
    buffer.seek(0)
    return send_file(
        buffer,
        as_attachment=True,
        download_name=f'FIR_{data.get("fir_number", "draft")}_{datetime.now().strftime("%Y%m%d")}.pdf',
        mimetype='application/pdf'
    )

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)