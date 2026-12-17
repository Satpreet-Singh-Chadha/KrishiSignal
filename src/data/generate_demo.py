"""Authored scenario only. No claim of genuine calls or verified translations."""
import csv, pathlib, datetime
ROOT=pathlib.Path(__file__).parent
# Separate fictional text corpus; labels used only for evaluation, never for scoring.
THEMES=[
('cotton_pink','Cotton','Maharashtra',['Jalna','Beed','Parbhani'],[
('en','Pink bollworm larvae found inside cotton bolls'),('mr','कापसाच्या बोंडात गुलाबी बोंडअळी दिसत आहे'),('hi','कपास के टिंडों में गुलाबी सुंडी दिखाई दे रही है'),('en','Cotton bolls are damaged by pink bollworm'),('mr','कापसाची बोंडे गुलाबी अळीमुळे खराब होत आहेत'),('hi','गुलाबी सुंडी कपास की फसल को नुकसान पहुँचा रही है')], [('en','How to deal with pink caterpillars eating cotton bolls?'),('mr','कापसाच्या बोंडात गुलाबी अळ्या आहेत काय करावे?'),('hi','कपास में गुलाबी इल्ली का प्रकोप है')]),
('cotton_water','Cotton','Maharashtra',['Jalna','Beed','Parbhani'],[
('en','Cotton plants wilting due to lack of irrigation'),('mr','पाणी मिळत नसल्याने कापसाची झाडे कोमेजत आहेत'),('hi','सिंचाई नहीं मिलने से कपास के पौधे मुरझा रहे हैं'),('en','Dry soil and insufficient water for cotton'),('mr','कापसाला पाणी कमी पडत आहे'),('hi','कपास के खेत की मिट्टी सूखी है पानी की कमी है')],[('en','No water for irrigating the cotton field'),('mr','कापूस पाण्याअभावी सुकत आहे'),('hi','कपास की फसल को सिंचाई का पानी नहीं मिल रहा')]),
('paddy_stem','Paddy','Odisha',['Cuttack','Puri','Kendrapara'],[
('en','Rice stem borer causing dead hearts in paddy'),('or','ଧାନ ଗଛର କାଣ୍ଡ ବିନ୍ଧା ପୋକ ଲାଗିଛି'),('hi','धान में तना छेदक कीट का प्रकोप है'),('en','Paddy shoots drying from stem borer infestation'),('or','ଧାନ କାଣ୍ଡରେ ପୋକ ଯୋଗୁଁ ଗଛ ଶୁଖୁଛି'),('hi','धान की बालियाँ तना छेदक से सूख रही हैं')],[('en','Stem borer attacking my rice plants'),('or','ଧାନରେ କାଣ୍ଡ ବିନ୍ଧା ପୋକର ସମସ୍ୟା'),('hi','धान के तने में छेद करने वाला कीड़ा')]),
('paddy_flood','Paddy','Odisha',['Cuttack','Puri','Kendrapara'],[
('en','Floodwater submerged the paddy field after heavy rain'),('or','ପ୍ରବଳ ବର୍ଷାରେ ଧାନ ଜମି ବୁଡ଼ିଯାଇଛି'),('hi','भारी बारिश से धान का खेत जलमग्न हो गया'),('en','Standing water damaging submerged rice seedlings'),('or','ଧାନ ଜମିରେ ବନ୍ୟା ପାଣି ଜମିଛି'),('hi','बाढ़ का पानी धान की फसल में भर गया')],[('en','Rice fields underwater following intense rainfall'),('or','ବନ୍ୟାରେ ଧାନ ଗଛ ପାଣିରେ ବୁଡ଼ିଛି'),('hi','बारिश के बाद धान के खेत में पानी भर गया')]),
('onion_price','Onion','Maharashtra',['Nashik','Pune','Ahmednagar'],[
('en','Onion selling price at local wholesale market is falling'),('mr','कांद्याला बाजारात कमी भाव मिळत आहे'),('hi','मंडी में प्याज का भाव गिर रहा है'),('en','Onion growers receiving low mandi prices'),('mr','कांद्याचा बाजारभाव घसरला आहे'),('hi','प्याज बेचने पर बहुत कम दाम मिल रहे हैं')],[('en','Wholesale onion rates have dropped sharply'),('mr','कांद्याला योग्य बाजारभाव मिळत नाही'),('hi','मंडी में प्याज के दाम बहुत कम हैं')]),
('onion_rot','Onion','Maharashtra',['Nashik','Pune','Ahmednagar'],[
('en','Stored onion bulbs rotting in the warehouse'),('mr','साठवणुकीत कांदा कुजत आहे'),('hi','गोदाम में रखा प्याज सड़ रहा है'),('en','Onions developing rot during storage'),('mr','गोदामातील कांदे खराब होत आहेत'),('hi','भंडारण के दौरान प्याज की गांठें सड़ रही हैं')],[('en','Rot damage in stored onion bulbs'),('mr','साठवलेले कांदे कुजायला लागले आहेत'),('hi','भंडार में प्याज खराब होकर सड़ रहा है')]),
('maize_army','Maize','Karnataka',['Belagavi','Dharwad','Gadag'],[
('en','Fall armyworm eating maize leaves and whorls'),('kn','ಮೆಕ್ಕೆಜೋಳದ ಸುಳಿಯಲ್ಲಿ ಸೈನಿಕ ಹುಳು ಎಲೆಗಳನ್ನು ತಿನ್ನುತ್ತಿದೆ'),('hi','मक्का में फॉल आर्मीवर्म पत्तियाँ खा रहा है'),('en','Maize leaves full of holes from fall armyworm'),('kn','ಮೆಕ್ಕೆಜೋಳದಲ್ಲಿ ಫಾಲ್ ಆರ್ಮಿವರ್ಮ್ ಕೀಟದ ಹಾವಳಿ'),('hi','मक्के के पौधे में सैनिक कीट का हमला')],[('en','Armyworm infestation in the maize crop'),('kn','ಮೆಕ್ಕೆಜೋಳಕ್ಕೆ ಸೈನಿಕ ಹುಳು ಕಾಟ'),('hi','मक्का में फॉल आर्मीवर्म का प्रकोप')]),
('maize_seed','Maize','Karnataka',['Belagavi','Dharwad','Gadag'],[
('en','Purchased maize seeds failed to germinate'),('kn','ಖರೀದಿಸಿದ ಮೆಕ್ಕೆಜೋಳದ ಬೀಜಗಳು ಮೊಳಕೆಯೊಡೆಯುತ್ತಿಲ್ಲ'),('hi','खरीदे हुए मक्का के बीज अंकुरित नहीं हुए'),('en','Poor emergence from newly planted maize seed'),('kn','ಮೆಕ್ಕೆಜೋಳದ ಬೀಜ ಮೊಳಕೆ ಕಡಿಮೆಯಾಗಿದೆ'),('hi','मक्का की बुवाई के बाद बीज नहीं उगे')],[('en','Maize seed germination failure after sowing'),('kn','ಬಿತ್ತಿದ ಮೆಕ್ಕೆಜೋಳದ ಬೀಜ ಮೊಳಕೆಯಾಗಿಲ್ಲ'),('hi','मक्का के बीजों का अंकुरण नहीं हो रहा')]),
]
if __name__=='__main__':
    fields=['id','date','state','district','crop','language','text','label']
    with (ROOT/'demo.csv').open('w',encoding='utf-8',newline='') as f, (ROOT/'eval.csv').open('w',encoding='utf-8',newline='') as e:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); z=csv.DictWriter(e,fieldnames=fields); z.writeheader()
        for label,crop,state,districts,docs,queries in THEMES:
            for i,(lang,text) in enumerate(docs):
                day=(7+i if i<2 else 13+(i-2)//2) # rising fictional scenario
                w.writerow(dict(id=f'{label}-{i}',date=f'2026-12-{day:02}',state=state,district=districts[i%3],crop=crop,language=lang,text=text,label=label))
            for i,(lang,text) in enumerate(queries): z.writerow(dict(id=f'test-{label}-{i}',date='2026-12-15',state=state,district=districts[0],crop=crop,language=lang,text=text,label=label))
        for i,text in enumerate(['How do I renew my driving licence?','रेलवे टिकट कैसे बुक करें?','ನನ್ನ ಬ್ಯಾಂಕ್ ಕಾರ್ಡ್ ಕಳೆದುಹೋಗಿದೆ']): z.writerow(dict(id=f'negative-{i}',date='2026-12-15',state='',district='',crop='',language=['en','hi','kn'][i],text=text,label='NONE'))
