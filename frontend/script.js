(() => {
    const $ = (s, r = document) => r.querySelector(s);
    const $$ = (s, r = document) => [...r.querySelectorAll(s)];
    const R = document.documentElement;
    R.classList.add('js');
    if (matchMedia('(prefers-reduced-motion:reduce)').matches) {
        R.classList.add('calm');
    }

    const uiIcon = (name, cls = 'ui-icon') => `<svg class="${cls}" aria-hidden="true"><use href="#icon-${name}"></use></svg>`;
    const assetIcon = (file, fallbackIcon = 'leaf', lg = false) =>
        `<img class="${lg ? 'asset-icon asset-icon-lg' : 'asset-icon'}" src="assets/${file}" alt="" loading="lazy">`;
    const symDot = hex => `<span class="sym-dot" style="background:${hex}" aria-hidden="true"></span>`;
    const symBadge = badge => badge.startsWith('#') ? symDot(badge) : uiIcon(badge);

    const E = {};
    $$('[data-i]').forEach(e => { E[e.dataset.i] = e.textContent; });

    const SB = {
        disease: [
            { id: 'paddy', d: 'Mancozeb 2g/L before 11 AM (10d).' },
            { id: 'tomato', d: 'Prune lower leaves; Chlorothalonil 2g/L.' },
            { id: 'cotton', d: 'Imidacloprid 0.5ml/L or 5% NSKE.' }
        ],
        soil: [
            { id: 'alluvial', d: 'pH 6.6, 68% hum, 0mm rain. Spray safe.' }
        ],
        fert: {
            crops: {
                Paddy: { d: 45, m: 20, u1: 35, u2: 20 },
                Wheat: { d: 50, m: 20, u1: 40, u2: 15 },
                Tomato: { d: 55, m: 25, u1: 30, u2: 25 }
            }
        },
        scheme: [
            { id: 'pmkisan', d: '₹6,000/yr in 3 DBT payouts.' },
            { id: 'pmfby', d: '2% Kharif, 1.5% Rabi cover.' },
            { id: 'kcc', d: 'Loans ≤₹3L at 4%; ≤₹1.6L free.' }
        ],
        know: [
            { id: 'sowing', d: 'Paddy 2cm, Wheat 4–5cm.' },
            { id: 'drip', d: 'Straw mulch & drip save water.' }
        ]
    };

    const T = {
        en: {
            ...E,
            lang: 'en-IN', sa: 'Active', ss: 'Standby', td: 'Dark Mode', ts: 'Sunlight Mode',
            ls: 'Listen', sp: 'Playing…', lb: 'Listen Aloud', sb2: 'Stop',
            vo: 'Verified · ICAR', vf: 'Verified · Offline', bo: 'Live AI + Weather', bf: 'Offline · Saved',
            ht: 'Simple, trustworthy answers in 4 steps', hs: 'Works online and stays helpful offline.',
            t1t: 'Ask', t1d: 'Speak, type your question, or upload a leaf photo.',
            t2t: 'Verify', t2d: 'Checks ICAR-backed farming guides and verified sheets.',
            t3t: 'Check weather & soil', t3d: 'Uses local weather, rain chance, and soil conditions.',
            t4t: 'Answer', t4d: 'Clear action steps in your language, even offline.',
            dev_btn: 'For developers',
            do: 'Fast AI photo scan', df: 'Offline ready', up: 'Upload Leaf',
            opt_menu: 'Menu Options', nd: 'Dashboard', bkd: 'Dashboard', no: 'Online', nf2: 'Offline', more_btn: 'More',
            bl: 'Leaf Scan', bs: 'Soil & Weather', bl_dock: 'Leaf', bs_dock: 'Weather', na: 'About',
            about_eye: 'ABOUT AGRIVEDA', about_title: 'About AgriVeda',
            about_desc: 'Offline-first AI farming companion built for Indian farmers in Telugu, Hindi, and English.',
            nc_btn: 'New Chat', t1n: 'gpt-oss-20b · EN / TE / HI', t2n: 'E5-Small · MultiBERT · ddgs', s4b: '100% Free',
            netOnSide: 'Online · Live AI', netOffSide: 'Offline · Phone AI',
            netOnSub: 'Offline fallback ready', netOffSub: 'Offline mode active',
            kb_lbl: 'Verified knowledge base', logout_btn: 'Logout',
            toastOffline: 'Offline mode on — using local AI & saved data',
            toastOnline: 'Back online',
            pk: {
                leaf: { q: 'My paddy leaves have brown spots. Spray?', t: 'leaf.jpg · 74 KB', a: SB.disease[0].d },
                soil: { q: 'Can I spray pesticide today?', t: 'GPS · 24°C · 68%', a: SB.soil[0].d },
                fert: { q: 'How much urea for paddy at 25 days?', t: 'Paddy · 25d', a: 'Apply 35kg Urea/ac in 2–3cm water.' },
                scheme: { q: 'Am I eligible for PM-KISAN?', t: 'PM-KISAN', a: SB.scheme[0].d }
            },
            views: {
                voice: { e: 'VOICE ASSISTANT', t: 'Multilingual Voice Assistant', d: 'Speak or type in Telugu, Hindi, or English; listen to answers aloud.' },
                disease: { e: 'CROP HEALTH', t: 'Crop Disease Detection', d: 'Upload a leaf photo (compressed for fast upload) or describe symptoms for instant guidance.' },
                soil: { e: 'FIELD CONDITIONS', t: 'Soil & Weather Intelligence', d: 'Check local rain chance, temperature, soil pH and spray safety before heading out.' },
                fert: { e: 'NUTRIENT PLANNER', t: 'Fertilizer Selection', d: 'Calculate stage-wise NPK quantities and estimate cost within your farm budget.' },
                scheme: { e: 'FARMER BENEFITS', t: 'Government Schemes', d: 'Explore PM-KISAN, PMFBY insurance and KCC loan eligibility, deadlines and steps.' },
                know: { e: 'ICAR LIBRARY', t: 'Agricultural Knowledge Assistant', d: 'Offline-ready sowing depth, spraying rules and water-saving guides.' }
            }
        },
        te: {
            lang: 'te-IN', opt_menu: 'మెనూ ఆప్షన్లు', nd: 'డ్యాష్‌బోర్డ్', nhome: 'హోమ్', nav_cta: 'AI ని అడగండి', bkd: 'డ్యాష్‌బోర్డ్', no: 'ఆన్‌లైన్', nf2: 'ఆఫ్‌లైన్', more_btn: 'మరిన్ని',
            cap1: '3 భాషల్లో వాయిస్', cap2: 'తక్షణ ఆకు స్కాన్', cap3: 'లైవ్ వాతావరణం & మండి', cap4: 'ఆఫ్‌లైన్ సిద్ధం',
            netOnSide: 'ఆన్‌లైన్ · లైవ్ AI', netOffSide: 'ఆఫ్‌లైన్ · ఫోన్ AI',
            netOnSub: 'ఆఫ్‌లైన్ బ్యాకప్ సిద్ధం', netOffSub: 'ఆఫ్‌లైన్ మోడ్ సిద్ధం',
            toastOffline: 'ఆఫ్‌లైన్ మోడ్ ఆన్ — లోకల్ AI & సేవ్ చేసిన డేటా ఉపయోగిస్తోంది',
            toastOnline: 'తిరిగి ఆన్‌లైన్‌లోకి వచ్చారు',
            bento_ml_eye: 'పంట మోడల్', bento_ml_title: 'తగిన పంటలు',
            bento_rain_eye: 'తేమ & వర్షం', bento_rain_title: 'స్ప్రే సమయం',
            spark_today: 'ఈరోజు', spark_3day: '3 రోజులు',
            sparkPeak: 'గరిష్టం', sparkMoisture: 'నేల తేమ', sparkHum: 'తేమ',
            td: 'డార్క్ మోడ్', ts: 'సన్‌లైట్ మోడ్', nf: 'ఫీచర్లు', nt: 'ట్రై', nh: 'విధానం', nc: 'తెరవండి →',
            pl: 'ICAR ధృవీకృతం · లైవ్ AI & ఆఫ్‌లైన్', h1: 'తెలివిగా సాగు చేయండి.', h1a: 'AI తో అధిక దిగుబడి.',
            sb: 'మాట్లాడండి, ఆకు ఫోటో, వాతావరణం చూడండి.', c1: 'అగ్రివేదను అడగండి', c2: 'ఆకు పరీక్షించండి',
            nc_btn: 'కొత్త చాట్',
            p1: 'తెలుగు', p2: 'వేగవంతమైన AI నిర్ధారణ', p3: 'ఉచితం', dn: 'మాట్లాడండి, ఆకు ఫోటో అప్‌లోడ్ చేయండి లేదా కింది అంశాన్ని ఎంచుకోండి.',
            fc_crop_t: 'పంట గైడ్లు & హ్యాండ్‌బుక్', fc_crop_d: 'ICAR విత్తన లోతు, స్ప్రే నియమాలు & నీటి పొదుపు సూచనలు.',
            fc_leaf_t: 'ఆకు తెగుళ్ల నిర్ధారణ', fc_leaf_d: 'ఆకు ఫోటో తీయండి లేదా లక్షణాలతో తక్షణ మందు తెలుసుకోండి.',
            fc_soil_t: 'నేల & పంట అనుకూలత', fc_soil_d: 'మీ నేల రకం, pH బట్టి లాభదాయకమైన పంటలు చూడండి.',
            fc_weather_t: 'వాతావరణం & స్ప్రే సమాచారం', fc_weather_d: 'GPS వర్షపాతం, ఉష్ణోగ్రత మరియు స్ప్రే సమయ సూచనలు.',
            fc_fert_t: 'ఎరువులు & NPK ప్రణాళిక', fc_fert_d: 'మీ బడ్జెట్ ప్రకారం యూరియా, DAP, MOP మోతాదు లెక్కించండి.',
            fc_scheme_t: 'ప్రభుత్వ పథకాలు & మద్దతు', fc_scheme_d: 'PM-KISAN, PMFBY బీమా & KCC రుణ అర్హత, చివరి తేదీలు.',
            dash_demo_eye: 'త్వరిత సమాధానం', dash_demo_title: 'ఇక్కడే ప్రశ్న అడగండి లేదా ఆకు ఫోటో పరీక్షించండి',
            kl: 'ఆకు', ks: 'వాతావరణం', kf: 'NPK', kc: 'పథకం', ls: 'వినండి', sp: 'వినిపిస్తోంది…',
            lb: 'వినండి', sb2: 'ఆపండి', vo: 'ధృవీకరించబడింది · ICAR', vf: 'ధృవీకరించబడింది · ఆఫ్‌లైన్', bo: 'లైవ్ AI + వాతావరణం', bf: 'ఆఫ్‌లైన్ · సేవ్ చేయబడింది',
            do: 'వేగవంతమైన AI ఫోటో స్కాన్', df: 'ఆఫ్‌లైన్ సిద్ధం', fe: 'రైతుల కోసం', ft: 'టూల్ తెరవడానికి ఆప్షన్ ఎంచుకోండి',
            fl: 'కింది ఏదైనా కార్డ్ ఎంచుకోండి — ప్రతిదీ ప్రత్యేక పేజీలో తెరుచుకుంటుంది.',
            f1t: 'వాయిస్ సహాయం', f1d: '3 భాషల్లో వినండి.', f2t: 'తెగుళ్ల స్కాన్', f2d: 'ఆకుతో మందు.',
            f3t: 'నేల, వాతావరణం', f3d: 'వర్ష, ఉష్ణోగ్రత చూడండి.', f4t: 'ఎరువుల ఎంపిక', f4d: 'తగిన NPK మోతాదు.',
            f5t: 'పథకాలు', f5d: 'PM-KISAN, PMFBY, KCC.', f6t: 'గైడ్లు', f6d: 'ICAR గైడ్లు ఫోన్‌లో.',
            k1: 'ICAR', k2: 'స్ప్రే', k3: 'నీరు', tr: 'తెరవండి →',
            bv: 'వాయిస్', bl: 'ఆకు స్కాన్', bs: 'నేల & వాతావరణం', bl_dock: 'ఆకు', bs_dock: 'నేల & వాతావరణం', bf2: 'ఎరువులు', bsc: 'పథకాలు', bk: 'గైడ్లు', na: 'గురించి',
            about_eye: 'అగ్రివేద గురించి', about_title: 'అగ్రివేద గురించి',
            about_desc: 'తెలుగు, హిందీ మరియు ఇంగ్లీష్‌లో భారతీయ రైతుల కోసం ఆన్‌లైన్ మరియు ఆఫ్‌లైన్ AI వ్యవసాయ సహాయకుడు.',
            sr: '0 KB · ఆఫ్‌లైన్', up: 'ఫోటో',
            he: 'ఇది ఎలా సహాయపడుతుంది', ht: '4 సులభమైన దశల్లో నమ్మకమైన సలహా', hs: 'ఆన్‌లైన్‌లో పనిచేస్తుంది, ఆఫ్‌లైన్‌లోనూ తోడుగా ఉంటుంది.',
            t1t: 'అడగండి', t1d: 'మాట్లాడండి, టైప్ చేయండి లేదా ఆకు ఫోటో అప్‌లోడ్ చేయండి.',
            t2t: 'ధృవీకరించండి', t2d: 'ICAR ఆమోదించిన వ్యవసాయ గైడ్లను పరిశీలిస్తుంది.',
            t3t: 'వాతావరణం & నేల', t3d: 'స్థానిక వాతావరణం, వర్ష అవకాశం & నేల పరిస్థితులు చూస్తుంది.',
            t4t: 'సమాధానం', t4d: 'మీ భాషలో స్పష్టమైన చర్యలు — ఆఫ్‌లైన్‌లో కూడా.',
            dev_btn: 'డెవలపర్ల కోసం', ro: 'ఆన్‌లైన్: Gemini + Groq', rf: 'ఆఫ్‌లైన్: Ollama లోకల్', sa: 'సక్రియం', ss: 'సిద్ధం',
            s1: 'వేగవంతమైన ఫోటో అప్‌లోడ్', s2: 'ఆఫ్‌లైన్ డేటా', kb_lbl: 'ధృవీకరించిన విజ్ఞాన స్థావరం', logout_btn: 'లాగ్అవుట్', s3: 'తెలుగు, హిందీ, ఇంగ్లీష్', s4: 'రైతులకు ఉచితం', s4b: '100% ఉచితం',
            fn: 'భారతీయ రైతుల కోసం · తెలుగు, హిందీ & ఇంగ్లీష్',
            pk: {
                leaf: { q: 'వరి ఆకు మచ్చలు. మందు కొట్టాలా?', t: 'leaf.jpg · 74 KB', a: 'ఉదయం 11 గంటలోపు మాంకోజెబ్ 2గ్రా/లీటర్ పిచికారీ చేయండి.' },
                soil: { q: 'ఈరోజు మందు స్ప్రే చేయవచ్చా?', t: 'GPS · 24°C · 68%', a: 'pH 6.6, 0mm వర్షం. స్ప్రే చేయడం సురక్షితం.' },
                fert: { q: '25 రోజుల వరికి ఎంత యూరియా వేయాలి?', t: 'వరి · 25 రోజులు', a: '2–3 సెం.మీ. నీటిలో ఎకరానికి 35 కిలోల యూరియా వేయండి.' },
                scheme: { q: 'నాకు PM-KISAN వస్తుందా?', t: 'PM-KISAN', a: 'సంవత్సరానికి ₹6,000 మూడు DBT విడతల్లో వస్తుంది.' }
            },
            views: {
                voice: { e: 'వాయిస్ సహాయం', t: 'బహుభాషా వాయిస్ అసిస్టెంట్', d: 'తెలుగు, హిందీ లేదా ఇంగ్లీష్‌లో మాట్లాడండి లేదా టైప్ చేయండి; సమాధానం వినండి.' },
                disease: { e: 'పంట ఆరోగ్యం', t: 'తెగుళ్ల గుర్తింపు', d: 'ఆకు ఫోటో అప్‌లోడ్ చేయండి (<80 KB) లేదా లక్షణాలను వివరించండి.' },
                soil: { e: 'పొలం పరిస్థితి', t: 'నేల & వాతావరణ సమాచారం', d: 'వర్షం, ఉష్ణోగ్రత, నేల pH మరియు స్ప్రే భద్రతను పరిశీలించండి.' },
                fert: { e: 'ఎరువుల ప్రణాళిక', t: 'ఎరువుల ఎంపిక', d: 'పంట దశల వారీగా NPK మోతాదు మరియు బడ్జెట్ ఖర్చును లెక్కించండి.' },
                scheme: { e: 'రైతు ప్రయోజనాలు', t: 'ప్రభుత్వ పథకాలు', d: 'PM-KISAN, PMFBY బీమా మరియు KCC రుణ అర్హత, చివరి తేదీలు చూడండి.' },
                know: { e: 'ICAR లైబ్రరీ', t: 'వ్యవసాయ గైడ్లు', d: 'విత్తన లోతు, స్ప్రే నియమాలు మరియు నీటి పొదుపు గైడ్లు.' }
            }
        },
        hi: {
            lang: 'hi-IN', opt_menu: 'मेनू विकल्प', nd: 'डैशबोर्ड', nhome: 'होम', nav_cta: 'AI से पूछें', bkd: 'डैशबोर्ड', no: 'ऑनलाइन', nf2: 'ऑफ़लाइन', more_btn: 'अधिक',
            cap1: '3 भाषाओं में वॉइस', cap2: 'त्वरित पत्ती स्कैन', cap3: 'लाइव मौसम व मंडी', cap4: 'ऑफ़लाइन तैयार',
            netOnSide: 'ऑनलाइन · लाइव AI', netOffSide: 'ऑफ़लाइन · फ़ोन AI',
            netOnSub: 'ऑफ़लाइन बैकअप तैयार', netOffSub: 'ऑफ़लाइन मोड तैयार',
            toastOffline: 'ऑफ़लाइन मोड चालू — लोकल AI और सहेजा डेटा उपयोग हो रहा है',
            toastOnline: 'वापस ऑनलाइन',
            bento_ml_eye: 'फ़सल मॉडल', bento_ml_title: 'उपयुक्त फ़सलें',
            bento_rain_eye: 'नमी व बारिश', bento_rain_title: 'स्प्रे समय',
            spark_today: 'आज', spark_3day: '3 दिन',
            sparkPeak: 'चरम', sparkMoisture: 'मिट्टी नमी', sparkHum: 'नमी',
            td: 'डार्क मोड', ts: 'लाइट मोड', nf: 'सुविधाएँ', nt: 'आज़माएँ', nh: 'तकनीक', nc: 'खोलें →',
            pl: 'ICAR-सत्यापित · लाइव AI व ऑफ़लाइन', h1: 'समझदारी से खेती करें।', h1a: 'AI से बेहतर पैदावार।',
            sb: 'बोलें, फोटो लें, मौसम व योजना जानें।', c1: 'एग्रीवेदा से पूछें', c2: 'पत्ती जांच करें',
            nc_btn: 'नई चैट',
            p1: 'हिन्दी में जवाब', p2: 'तेज़ AI पत्ती जांच', p3: 'मुफ़्त', dn: 'बोलें, पत्ती की फोटो डालें या नीचे कोई विषय चुनें।',
            fc_crop_t: 'फसल गाइड और हैंडबुक', fc_crop_d: 'ICAR बुवाई गहराई, छिड़काव नियम और जल बचत सलाह।',
            fc_leaf_t: 'पत्ती रोग पहचान', fc_leaf_d: 'पत्ती की फोटो अपलोड करें या लक्षण चुनकर तुरंत सलाह पाएं।',
            fc_soil_t: 'मिट्टी और उपयुक्त फसलें', fc_soil_d: 'मिट्टी के प्रकार और pH के अनुसार उपयुक्त फसलें देखें।',
            fc_weather_t: 'मौसम और छिड़काव जांच', fc_weather_d: 'GPS बारिश, तापमान और लाइव छिड़काव सुरक्षा सलाह।',
            fc_fert_t: 'खाद और NPK योजना', fc_fert_d: 'अपने बजट के अनुसार यूरिया, DAP और MOP की मात्रा जानें।',
            fc_scheme_t: 'सरकारी योजनाएँ और सहायता', fc_scheme_d: 'PM-KISAN, PMFBY बीमा और KCC ऋण पात्रता व अंतिम तिथि।',
            dash_demo_eye: 'त्वरित सहायता', dash_demo_title: 'यहीं सवाल पूछें, बोलें या पत्ती की फोटो जांचें',
            kl: 'पत्ती', ks: 'मौसम', kf: 'NPK', kc: 'योजना', ls: 'सुनें', sp: 'बोल रहा है…',
            lb: 'सुनें', sb2: 'रोकें', vo: 'सत्यापित · ICAR', vf: 'सत्यापित · ऑफ़लाइन', bo: 'लाइव AI + मौसम', bf: 'ऑफ़लाइन · सहेजा गया',
            do: 'तेज़ AI फोटो स्कैन', df: 'ऑफ़लाइन तैयार', fe: 'किसानों के लिए', ft: 'टूल खोलने के लिए विकल्प चुनें',
            fl: 'नीचे कोई भी विकल्प चुनें — हर टूल अपने अलग पेज पर खुलेगा।',
            f1t: 'वॉइस', f1d: '3 भाषाओं में।', f2t: 'रोग स्कैन', f2d: 'पत्ते से रोग जानें।',
            f3t: 'मिट्टी, मौसम', f3d: 'बारिश व तापमान देखें.', f4t: 'खाद चयन', f4d: 'सही NPK जानें.',
            f5t: 'योजनाएँ', f5d: 'PM-KISAN, PMFBY, KCC।', f6t: 'गाइड', f6d: 'ICAR गाइड फ़ोन में.',
            k1: 'ICAR', k2: 'स्प्रे', k3: 'जल बचत', tr: 'खोलें →',
            bv: 'वॉइस', bl: 'पत्ती स्कैन', bs: 'मिट्टी व मौसम', bl_dock: 'पत्ती', bs_dock: 'मिट्टी व मौसम', bf2: 'खाद चयन', bsc: 'योजनाएँ', bk: 'गाइड', na: 'हमारे बारे में',
            about_eye: 'एग्रीवेदा के बारे में', about_title: 'एग्रीवेदा के बारे में',
            about_desc: 'तेलुगु, हिन्दी और अंग्रेज़ी में भारतीय किसानों के लिए ऑनलाइन और ऑफ़लाइन AI कृषि सहायक।',
            sr: 'ऑफ़लाइन · 0 KB', up: 'फोटो',
            he: 'यह कैसे मदद करता है', ht: '4 आसान चरणों में भरोसेमंद सलाह', hs: 'ऑनलाइन चले और ऑफ़लाइन भी साथ दे।',
            t1t: 'पूछें', t1d: 'बोलें, लिखें या फसल की पत्ती की फोटो डालें।',
            t2t: 'जाँचें', t2d: 'ICAR से प्रमाणित कृषि गाइड और सलाह मिलाता है।',
            t3t: 'मौसम व मिट्टी देखें', t3d: 'स्थानीय मौसम, बारिश की संभावना और मिट्टी देखता है।',
            t4t: 'जवाब पाएं', t4d: 'आपकी भाषा में साफ़ और आसान कदम — ऑफ़लाइन भी।',
            dev_btn: 'डेवलपर्स के लिए', ro: 'ऑनलाइन: Gemini + Groq', rf: 'ऑफ़लाइन: Ollama लोकल', sa: 'चालू', ss: 'तैयार',
            s1: 'तेज़ पत्ती अपलोड', s2: 'ऑफ़लाइन डेटा', kb_lbl: 'सत्यापित कृषि ज्ञान आधार', logout_btn: 'लॉगआउट', s3: 'तेलुगु, हिन्दी, अंग्रेज़ी', s4: 'किसानों के लिए मुफ़्त', s4b: '100% मुफ़्त',
            fn: 'भारतीय किसानों के लिए · तेलुगु, हिन्दी और अंग्रेज़ी',
            pk: {
                leaf: { q: 'धान की पत्ती पर भूरे धब्बे हैं. दवा?', t: 'leaf.jpg · 74 KB', a: 'सुबह 11 बजे से पहले मैंकोज़ेब 2g/लीटर छिड़कें।' },
                soil: { q: 'क्या आज छिड़काव करना सही है?', t: 'GPS · 24°C · 68%', a: 'pH 6.6, बारिश 0mm। आज छिड़काव सुरक्षित है।' },
                fert: { q: '25 दिन के धान में कितनी यूरिया डालें?', t: 'धान · 25 दिन', a: '2–3 सेमी पानी में 35 किग्रा/एकड़ यूरिया डालें।' },
                scheme: { q: 'क्या मुझे PM-KISAN मिलेगा?', t: 'PM-KISAN', a: 'सालाना ₹6,000 तीन DBT किस्तों में मिलता है।' }
            },
            views: {
                voice: { e: 'वॉइस सहायक', t: 'बहुभाषी वॉइस असिस्टेंट', d: 'हिन्दी, तेलुगु या अंग्रेज़ी में बोलकर या लिखकर पूछें और जवाब सुनें।' },
                disease: { e: 'फसल स्वास्थ्य', t: 'फसल रोग पहचान', d: 'पत्ती की फोटो अपलोड करें (<80 KB) या लक्षण चुनकर तुरंत सलाह पाएं।' },
                soil: { e: 'खेत की स्थिति', t: 'मिट्टी और मौसम जानकारी', d: 'बारिश, तापमान, मिट्टी pH और छिड़काव की सुरक्षा जांचें।' },
                fert: { e: 'खाद योजना', t: 'खाद चयन और बजट', d: 'फसल और अवस्था के अनुसार NPK की मात्रा और खर्च जानें।' },
                scheme: { e: 'सरकारी लाभ', t: 'सरकारी योजनाएँ', d: 'PM-KISAN, PMFBY बीमा और KCC ऋण की पात्रता व आवेदन प्रक्रिया देखें।' },
                know: { e: 'ICAR लाइब्रेरी', t: 'कृषि ज्ञान गाइड', d: 'बुवाई की गहराई, छिड़काव नियम और जल बचत के तरीके।' }
            }
        }
    };

    const U = {
        en: { ph: 'Photo', ds: 'Describe', up: 'Tap to upload or take a leaf photo', lite: 'Snap or choose a clear photo for instant diagnosis', tipDay: 'Daylight', tipOne: 'One leaf', tipClose: 'Close up', smp: 'Or try a sample', sym: 'What do you see?', wh: 'What it is', td: 'What to do', sv: 'Severity', cf: 'Confidence', dl: 'Detect my location', or: 'or enter values', sl: 'Soil type', tp: 'Temperature', rn: 'Rain chance', pH: 'Soil pH', cr: 'Best crops now', rt: 'Rain timing', ft: 'Fertilizing time', cp: 'Crop', sg: 'Growth stage', ac: 'Land (acres)', bg: 'Budget (₹)', cs: 'Estimated cost', ok: 'Within budget', ask: 'Ask', act: 'Active', end: 'Last date', el: 'Who can apply', dc: 'Documents', bn: 'Benefit', ap: 'How to apply', ty: 'Type your question…', ex: 'Try asking', lng: 'Language', sp: 'Speak', tapSpeak: 'Tap microphone to speak', listenEmptyTip: 'Ask a question first to hear the answer', or2: 'Or just ask', sc: 'Pick a scheme', tpk: 'Pick a topic', copy: 'Copy', copied: 'Copied', speakOne: 'Read aloud', voiceListening: 'Listening… speak clearly', voiceRecPrompt: 'Recording… tap microphone to send', voiceTranscribing: 'Transcribing…', voiceEmptyToast: "Didn't catch that — please try speaking again", voicePermDeniedToast: 'Microphone access blocked — allow mic permission or type your question', voiceAutoplayToast: 'Tap Listen Aloud to hear the answer', voiceStop: 'Stop', voiceUnsupported: 'Voice input is not supported in this browser. Type or tap a prompt below.', voiceDenied: 'Microphone permission was denied. Allow mic access or type your question.', voiceNetErr: 'Voice recognition requires an internet connection. Type your question or use offline suggestions.', voiceFail: 'Could not start microphone. Please try again or type your question.', voiceWelcomeTitle: 'Ask AgriVeda anything about your farm', voiceWelcomeSub: 'Tap the microphone orb or choose a question below in Telugu, Hindi, or English.' },
        te: { ph: 'ఫోటో', ds: 'వివరించండి', up: 'ఆకు ఫోటో తీయండి లేదా అప్‌లోడ్ చేయండి', lite: 'తక్షణ AI నిర్ధారణ కోసం స్పష్టమైన ఫోటో ఎంచుకోండి', tipDay: 'పగటి వెలుగు', tipOne: 'ఒక ఆకు', tipClose: 'దగ్గరగా', smp: 'లేదా నమూనా చూడండి', sym: 'మీకు ఏమి కనిపిస్తోంది?', wh: 'ఇది ఏమిటి', td: 'ఏం చేయాలి', sv: 'తీవ్రత', cf: 'నమ్మకం', dl: 'నా లొకేషన్ గుర్తించు', or: 'లేదా విలువలు ఇవ్వండి', sl: 'నేల రకం', tp: 'ఉష్ణోగ్రత', rn: 'వర్ష అవకాశం', pH: 'నేల pH', cr: 'ఇప్పుడు అనుకూల పంటలు', rt: 'వర్షం సమయం', ft: 'ఎరువు వేసే సమయం', cp: 'పంట', sg: 'దశ', ac: 'భూమి (ఎకరాలు)', bg: 'బడ్జెట్ (₹)', cs: 'అంచనా ఖర్చు', ok: 'బడ్జెట్‌లో ఉంది', ask: 'అడగండి', act: 'అందుబాటులో', end: 'చివరి తేదీ', el: 'ఎవరు అర్హులు', dc: 'పత్రాలు', bn: 'లాభం', ap: 'ఎలా దరఖాస్తు చేయాలి', ty: 'మీ ప్రశ్న టైప్ చేయండి…', ex: 'ఇలా అడగండి', lng: 'భాష', sp: 'మాట్లాడండి', tapSpeak: 'మాట్లాడటానికి మైక్ నొక్కండి', listenEmptyTip: 'సమాధానం వినడానికి ముందు ప్రశ్న అడగండి', or2: 'లేదా ప్రశ్న అడగండి', sc: 'ఎంచుకోండి', tpk: 'అంశం ఎంచుకోండి', copy: 'కాపీ', copied: 'కాపీ అయింది', speakOne: 'వినండి', voiceListening: 'వింటోంది… స్పష్టంగా మాట్లాడండి', voiceRecPrompt: 'రికార్డింగ్… పంపడానికి మైక్ నొక్కండి', voiceTranscribing: 'టెక్స్ట్‌గా మారుస్తోంది…', voiceEmptyToast: 'సరిగ్గా వినిపించలేదు — దయచేసి మళ్లీ మాట్లాడండి', voicePermDeniedToast: 'మైక్రోఫోన్ అనుమతి నిలిపివేయబడింది — అనుమతి ఇవ్వండి లేదా టైప్ చేయండి', voiceAutoplayToast: 'సమాధానం వినడానికి "వినండి" నొక్కండి', voiceStop: 'ఆపండి', voiceUnsupported: 'ఈ బ్రౌజర్‌లో వాయిస్ ఇన్‌పుట్ అందుబాటులో లేదు. టైప్ చేయండి లేదా సూచన ఎంచుకోండి.', voiceDenied: 'మైక్రోఫోన్ అనుమతి నిరాకరించబడింది. టైప్ చేసి అడగండి.', voiceNetErr: 'వాయిస్ గుర్తింపుకు ఇంటర్నెట్ అవసరం. టైప్ చేసి ఆఫ్‌లైన్ సమాధానం పొందండి.', voiceFail: 'మైక్రోఫోన్ ప్రారంభం కాలేదు. మళ్లీ ప్రయత్నించండి లేదా టైప్ చేయండి.', voiceWelcomeTitle: 'మీ పొలం గురించి అగ్రివేదను ఏదైనా అడగండి', voiceWelcomeSub: 'కింది మైక్ నొక్కండి లేదా మీ ప్రశ్నను ఎంచుకోండి.' },
        hi: { ph: 'फोटो', ds: 'बताइए', up: 'पत्ती की फोटो खींचें या अपलोड करें', lite: 'तुरंत AI जांच के लिए साफ़ फोटो चुनें', tipDay: 'दिन की रोशनी', tipOne: 'एक पत्ती', tipClose: 'नज़दीक से', smp: 'या नमूना देखें', sym: 'आपको क्या दिख रहा है?', wh: 'यह क्या है', td: 'क्या करें', sv: 'गंभीरता', cf: 'भरोसा', dl: 'मेरी लोकेशन पता करें', or: 'या मान दर्ज करें', sl: 'मिट्टी का प्रकार', tp: 'तापमान', rn: 'बारिश की संभावना', pH: 'मिट्टी pH', cr: 'अभी उपयुक्त फसलें', rt: 'बारिश का समय', ft: 'खाद देने का समय', cp: 'फसल', sg: 'अवस्था', ac: 'ज़मीन (एकड़)', bg: 'बजट (₹)', cs: 'अनुमानित खर्च', ok: 'बजट के अंदर', ask: 'पूछें', act: 'चालू', end: 'अंतिम तिथि', el: 'कौन पात्र है', dc: 'दस्तावेज़', bn: 'लाभ', ap: 'आवेदन कैसे करें', ty: 'अपना सवाल लिखें…', ex: 'ऐसे पूछें', lng: 'भाषा', sp: 'बोलें', tapSpeak: 'बोलने के लिए माइक दबाएं', listenEmptyTip: 'जवाब सुनने के लिए पहले एक सवाल पूछें', or2: 'या सीधे पूछें', sc: 'चुनें', tpk: 'विषय चुनें', copy: 'कॉपी', copied: 'कॉपी हुआ', speakOne: 'सुनें', voiceListening: 'सुन रहा है… साफ़ बोलें', voiceRecPrompt: 'रिकॉर्डिंग… भेजने के लिए माइक दबाएं', voiceTranscribing: 'आवाज़ को लिखा जा रहा है…', voiceEmptyToast: 'आवाज़ साफ़ नहीं मिली — कृपया फिर से बोलें', voicePermDeniedToast: 'माइक्रोफ़ोन अनुमति बंद है — अनुमति दें या अपना सवाल लिखें', voiceAutoplayToast: 'जवाब सुनने के लिए "सुनें" दबाएं', voiceStop: 'रोकें', voiceUnsupported: 'इस ब्राउज़र में वॉइस इनपुट उपलब्ध नहीं है। लिखें या नीचे का सुझाव चुनें।', voiceDenied: 'माइक्रोफ़ोन की अनुमति नहीं मिली। कृपया टाइप करके पूछें।', voiceNetErr: 'वॉइस पहचान के लिए इंटरनेट चाहिए। अपना सवाल लिखें या ऑफ़लाइन सुझाव चुनें।', voiceFail: 'माइक्रोफ़ोन शुरू नहीं हो सका। दोबारा प्रयास करें या लिखकर पूछें।', voiceWelcomeTitle: 'अपनी खेती से जुड़ा कोई भी सवाल पूछें', voiceWelcomeSub: 'नीचे माइक दबाएं या कोई भी सवाल चुनें।' }
    };

    const VOICE_CHIPS = {
        en: [
            ['leaf', 'leaf', 'My paddy leaves have brown spots. What spray should I use?'],
            ['cloud', 'cloud', 'Can I spray pesticides today in my field?'],
            ['chart', 'chart', "What is today's paddy and wheat mandi price?"],
            ['flask', 'flask', 'How much Urea and DAP for paddy at 25 days?'],
            ['shield', 'shield', 'Am I eligible for PM-KISAN and PMFBY insurance?'],
            ['spark', 'spark', 'Best crop to sow now in alluvial soil with pH 6.6?']
        ],
        te: [
            ['leaf', 'leaf', 'వరి ఆకులపై గోధుమ మచ్చలు ఉన్నాయి, ఏ మందు వేయాలి?'],
            ['cloud', 'cloud', 'ఈరోజు పొలంలో పురుగుమందు స్ప్రే చేయవచ్చా?'],
            ['chart', 'chart', 'ఈరోజు వరి మరియు మిర్చి మండి ధర ఎంత?'],
            ['flask', 'flask', '25 రోజుల వరికి ఎంత యూరియా మరియు DAP వేయాలి?'],
            ['shield', 'shield', 'PM-KISAN మరియు PMFBY పంట బీమాకు నేను అర్హుడినా?'],
            ['spark', 'spark', 'ఒండ్రు నేల మరియు pH 6.6 కు ఇప్పుడు ఏ పంట ఉత్తమం?']
        ],
        hi: [
            ['leaf', 'leaf', 'धान की पत्ती पर भूरे धब्बे हैं, कौन सा स्प्रे करें?'],
            ['cloud', 'cloud', 'क्या आज खेत में कीटनाशक छिड़काव करना सुरक्षित है?'],
            ['chart', 'chart', 'आज धान और गेहूं का ताज़ा मंडी भाव क्या है?'],
            ['flask', 'flask', '25 दिन के धान में कितनी यूरिया और DAP डालें?'],
            ['shield', 'shield', 'क्या मैं PM-KISAN और PMFBY फसल बीमा के लिए पात्र हूँ?'],
            ['spark', 'spark', 'दोमट मिट्टी और pH 6.6 में अभी कौन सी फसल बोएँ?']
        ]
    };

    const L = {
        en: {
            crops: { Paddy: 'Paddy', Wheat: 'Wheat', Tomato: 'Tomato', Sugarcane: 'Sugarcane', Cotton: 'Cotton', Soybean: 'Soybean', Chickpea: 'Chickpea', Groundnut: 'Groundnut', Millets: 'Millets', Pulses: 'Pulses' },
            stages: ['Basal', 'Vegetative', 'Flowering'],
            fn: { Urea: 'Urea · nitrogen', DAP: 'DAP · phosphorus', MOP: 'MOP · potash' },
            fnShort: { Urea: 'Urea', DAP: 'DAP', MOP: 'MOP' },
            npkEye: 'NPK LEVELS', npkTitle: 'Nutrient Breakdown',
            acUnit: 'ac', kgUnit: 'kg', left: 'left', tipLabel: 'Tip',
            overBud: (diff, item) => `₹${diff} over budget. Buy ${item} first and add the rest in the next dose.`,
            priceNote: 'Indicative shop prices (Urea ₹6, DAP ₹27, MOP ₹34 per kg). Check your local rate.',
            tips: {
                Paddy: [
                    'Mix DAP and MOP evenly into the top soil before transplanting.',
                    'Keep 2–3cm standing water and broadcast Urea evenly.',
                    'Apply Urea and MOP on moist soil before panicle initiation.'
                ],
                Wheat: [
                    'Drill DAP and MOP below the seed furrow at sowing.',
                    'Top-dress Urea right after Day 21 irrigation.',
                    'Apply Urea and MOP after second irrigation before booting.'
                ],
                Tomato: [
                    'Add 4t FYM and mix DAP and MOP into beds before transplanting.',
                    'Side-dress Urea near plant roots followed by light watering.',
                    'Apply Urea, MOP, and Boron spray at bloom for fruit set.'
                ]
            },
            soils: { Alluvial: 'Alluvial', Black: 'Black', 'Red Sandy': 'Red Sandy' },
            qw: 'Quick Weather',
            presets: { sunny: 'Sunny', cloudy: 'Cloudy', rainy: 'Rainy' },
            tempLbl: ['Cool', 'Warm', 'Very Hot'],
            rainLbl: ['Low chance', 'Possible', 'High chance'],
            rainShort: ['Low', 'Possible', 'High'],
            phLbl: ['Acidic · Add lime', 'Balanced · Great for crops', 'Alkaline · Add gypsum'],
            phShort: ['Acidic', 'Balanced', 'Alkaline'],
            verdicts: {
                stop: 'Pause spraying — rain is likely soon.',
                hot: 'Too hot right now — spray after 5 PM.',
                mild: 'Light showers possible — spray early morning.',
                ok: 'Safe to spray today. Best before 11 AM.'
            },
            rainTimes: {
                high: 'Rain likely within 18 hours. Keep sprays and fertilizer dry.',
                mid: 'Light showers possible this week.',
                low: 'Mostly dry this week. Plan normal irrigation.'
            },
            fertTimes: {
                high: 'Wait 2 days after rain stops, then apply.',
                hot: 'Apply in the evening with light irrigation.',
                ok: 'Apply early morning when soil is moist.'
            },
            locNoSup: 'Location not supported. Enter values below.',
            locFinding: 'Finding your location…',
            locLive: 'Live Satellite & Weather',
            locData: 'using sample field data',
            locBlocked: 'Location blocked. Enter values below.',
            disEmpty: 'Could not match that. Pick a symptom above or upload a photo.',
            photoTag: 'Photo check', sampleTag: 'Sample result', descTag: 'From your description',
            disFoot: 'Quick guide only. For a serious outbreak, confirm with your local agriculture officer.',
            sym: [['#EAB308', 'Yellow leaves', 'yellow leaves'], ['#78350F', 'Brown spots', 'brown spots'], ['scissors', 'Holes in leaves', 'holes in leaves'], ['#E2E8F0', 'White powder', 'white powder'], ['leaf', 'Sticky, curled leaves', 'sticky curled leaves']],
            dis: {
                paddy: { n: 'Brown Spot (Paddy)', what: 'A fungal disease that makes brown oval spots on paddy leaves. Common when soil is low in potash.', steps: [['flask', 'Spray Mancozeb, 2 g per litre of water'], ['clock', 'Spray before 11 AM, never in strong sun'], ['refresh', 'Repeat after 10 days if spots spread'], ['leaf', 'Add potash (MOP) if soil is poor']] },
                tomato: { n: 'Tomato Blight', what: 'Dark rings show on lower leaves first, then climb upward in humid, wet weather.', steps: [['scissors', 'Cut and burn the lowest infected leaves'], ['flask', 'Spray Chlorothalonil, 2 g per litre'], ['wind', 'Keep plants spaced for air flow'], ['drop', 'Water at the base, not on leaves']] },
                cotton: { n: 'Cotton Aphids', what: 'Tiny sap-sucking insects gather under leaves, curl them and leave a sticky shine.', steps: [['flask', 'Spray Imidacloprid, 0.5 ml per litre'], ['leaf', 'Or use 5% neem seed extract (NSKE)'], ['search', 'Check leaf undersides every week']] },
                yellow: { n: 'Yellow Leaves (low nitrogen)', what: 'Pale yellow older leaves usually mean the crop needs more nitrogen.', steps: [['leaf', 'Top-dress Urea, about 20 kg per acre'], ['drop', 'Apply on moist soil, not before heavy rain'], ['search', 'If veins stay green, also check zinc or iron']] },
                mildew: { n: 'Powdery Mildew', what: 'A white powder coats the leaves and weakens the plant in warm days and cool nights.', steps: [['flask', 'Spray wettable sulphur, 3 g per litre'], ['scissors', 'Remove badly coated leaves'], ['wind', 'Avoid crowding and keep leaves dry']] },
                worm: { n: 'Leaf-eating Caterpillar', what: 'Ragged holes and green droppings show caterpillars feeding, mostly at night.', steps: [['search', 'Check at dusk and hand-pick if few'], ['leaf', 'Spray 5% neem seed extract'], ['shield', 'Use pheromone traps to track moths']] },
                healthy: { n: 'Healthy Leaf', what: 'No clear sign of disease. Keep watching the underside of leaves.', steps: [['search', 'Check leaf undersides weekly'], ['drop', 'Avoid wetting leaves late evening'], ['leaf', 'Keep fertilizer balanced']] }
            },
            sch: {
                pmkisan: { n: 'PM-KISAN', k: '₹6,000 per year', sub: '3 payments of ₹2,000 straight to your bank account', end: 'Open all year', endNote: 'Payments come in Apr–Jul, Aug–Nov and Dec–Mar', elig: ['Own cultivable land', 'Aadhaar linked to your bank account', 'eKYC completed'], docs: ['Aadhaar', 'Land record', 'Bank passbook'], apply: 'Register at pmkisan.gov.in or your nearest CSC. Income-tax payers and institutional landholders are not eligible.' },
                pmfby: { n: 'PMFBY Crop Insurance', k: 'Cover for crop loss', sub: 'Pay only 2% (Kharif) or 1.5% (Rabi) of the sum insured', end: 'Before the season cut-off', endNote: 'Usual last dates: 31 Jul (Kharif), 31 Dec (Rabi). Confirm with your bank or CSC.', elig: ['Any farmer growing a notified crop', 'Loan farmers are enrolled by the bank', 'Report crop loss within 72 hours'], docs: ['Aadhaar', 'Land or sowing certificate', 'Bank passbook'], apply: 'Apply through your bank, CSC or pmfby.gov.in before sowing season ends.' },
                kcc: { n: 'Kisan Credit Card', k: 'Farm loan at 4%', sub: 'Up to ₹3 lakh at 4% with timely repayment; up to ₹1.6 lakh without collateral', end: 'Open all year', endNote: 'Renew every year with timely repayment', elig: ['Farmers, tenant farmers and sharecroppers', 'Animal husbandry and fisheries farmers', 'Land or tenancy proof'], docs: ['Aadhaar', 'Land record or tenancy proof', 'Passport photo'], apply: 'Visit any bank branch or cooperative society.' }
            },
            knTag: 'ICAR Guide',
            kn: {
                sowing: { t: 'Sowing Depth', d: 'Paddy 2cm, Wheat 4–5cm.', m: ['Wheat 4–5 cm', 'Paddy 2 cm', '15% seed saved'] },
                pest: { t: 'Spray Rules', d: 'Spray in the morning or evening and keep a 7-day gap between sprays.', m: ['Morning / evening', 'Exact dose', '7-day gap'] },
                drip: { t: 'Save 45% Water', d: 'Straw mulch and drip irrigation save water and cut weeds.', m: ['45% saved', 'Less weeds', 'More yield'] }
            }
        },
        te: {
            crops: { Paddy: 'వరి', Wheat: 'గోధుమ', Tomato: 'టమాట', Sugarcane: 'చెరకు', Cotton: 'పత్తి', Soybean: 'సోయాబీన్', Chickpea: 'శనగలు', Groundnut: 'వేరుశనగ', Millets: 'చిరుధాన్యాలు', Pulses: 'పప్పుధాన్యాలు' },
            stages: ['ప్రారంభ దశ', 'పెరుగుదల దశ', 'పూత దశ'],
            fn: { Urea: 'యూరియా · నత్రజని', DAP: 'DAP · ఫాస్పరస్', MOP: 'MOP · పొటాష్' },
            fnShort: { Urea: 'యూరియా', DAP: 'DAP', MOP: 'MOP' },
            npkEye: 'NPK స్థాయిలు', npkTitle: 'పోషకాల విభజన',
            acUnit: 'ఎకరాలు', kgUnit: 'కిలోలు', left: 'మిగిలింది', tipLabel: 'సూచన',
            overBud: (diff, item) => `బడ్జెట్ కంటే ₹${diff} ఎక్కువ. ముందు ${item} కొని, మిగతాది తదుపరి దఫాలో వేయండి.`,
            priceNote: 'సూచన ధరలు (యూరియా ₹6, DAP ₹27, MOP ₹34/కిలో). మీ స్థానిక రేటు చూడండి.',
            tips: {
                Paddy: [
                    'నాట్లు వేసే ముందు DAP మరియు MOP ను దమ్ము నేలలో సమానంగా కలపండి.',
                    'యూరియా వేసేటప్పుడు పొలంలో 2–3 సెం.మీ. నీరు ఉంచండి.',
                    'పూతకు ముందు తడి నేలపై యూరియా మరియు MOP వేయండి.'
                ],
                Wheat: [
                    'విత్తేటప్పుడు DAP మరియు MOP ను నాగలి చాలులో వేయండి.',
                    '21వ రోజు నీరు కట్టిన తర్వాత యూరియా పైపాటుగా వేయండి.',
                    'కంకి దశకు ముందు నీటి తడి తర్వాత యూరియా మరియు MOP వేయండి.'
                ],
                Tomato: [
                    'నాటే ముందు 4 టన్నుల పశువుల ఎరువుతో పాటు DAP, MOP పాదుల్లో కలపండి.',
                    'మొక్కల మొదళ్ల దగ్గర యూరియా వేసి తేలికపాటి నీరు కట్టండి.',
                    'పూత సమయంలో యూరియా, MOP తో పాటు బోరాన్ పిచికారీ చేయండి.'
                ]
            },
            soils: { Alluvial: 'ఒండ్రు నేల', Black: 'నల్ల రేగడి', 'Red Sandy': 'ఎర్ర ఇసుక' },
            qw: 'త్వరిత వాతావరణం',
            presets: { sunny: 'ఎండగా', cloudy: 'మబ్బుగా', rainy: 'వర్షం' },
            tempLbl: ['చల్లగా', 'వెచ్చగా', 'చాలా వేడి'],
            rainLbl: ['తక్కువ అవకాశం', 'అవకాశం ఉంది', 'ఎక్కువ అవకాశం'],
            rainShort: ['తక్కువ', 'అవకాశం', 'ఎక్కువ'],
            phLbl: ['ఆమ్ల నేల · సున్నం కలపండి', 'సమతుల్యం · పంటలకు ఉత్తమం', 'క్షార నేల · జిప్సం వేయండి'],
            phShort: ['ఆమ్లం', 'సమతుల్యం', 'క్షారం'],
            verdicts: {
                stop: 'స్ప్రే ఆపండి — త్వరలో వర్షం పడే అవకాశం ఉంది.',
                hot: 'ఇప్పుడు చాలా వేడిగా ఉంది — సాయంత్రం 5 తర్వాత స్ప్రే చేయండి.',
                mild: 'చిరుజల్లుల అవకాశం — ఉదయాన్నే స్ప్రే చేయండి.',
                ok: 'ఈరోజు స్ప్రే చేయవచ్చు. ఉదయం 11 గంటలోపు ఉత్తమం.'
            },
            rainTimes: {
                high: '18 గంటల్లో వర్షం రావచ్చు. స్ప్రేలు, ఎరువులు పొడిగా ఉంచండి.',
                mid: 'ఈ వారం తేలికపాటి వర్షాలు పడవచ్చు.',
                low: 'ఈ వారం పొడిగా ఉంటుంది. సాధారణ నీటి తడులు ఇవ్వండి.'
            },
            fertTimes: {
                high: 'వర్షం తగ్గిన 2 రోజుల తర్వాత వేయండి.',
                hot: 'సాయంత్రం వేళ తేలికపాటి నీటి తడితో వేయండి.',
                ok: 'నేల తడిగా ఉన్న ఉదయాన్నే వేయండి.'
            },
            locNoSup: 'లొకేషన్ సపోర్ట్ లేదు. కింది విలువలు ఇవ్వండి.',
            locFinding: 'మీ లొకేషన్ గుర్తిస్తోంది…',
            locLive: 'లైవ్ శాటిలైట్ & వాతావరణం',
            locData: 'నమూనా పొలం డేటాతో చూపిస్తోంది',
            locBlocked: 'లొకేషన్ అనుమతి లేదు. కింది విలువలు ఇవ్వండి.',
            disEmpty: 'సరిపోలలేదు. పైన లక్షణం ఎంచుకోండి లేదా ఫోటో అప్‌లోడ్ చేయండి.',
            photoTag: 'ఫోటో పరీక్ష', sampleTag: 'నమూనా ఫలితం', descTag: 'మీ వివరణ ఆధారంగా',
            disFoot: 'ఇది ప్రాథమిక గైడ్ మాత్రమే. తీవ్ర సమస్య ఉంటే స్థానిక వ్యవసాయ అధికారిని సంప్రదించండి.',
            sym: [['#EAB308', 'పసుపు ఆకులు', 'yellow leaves'], ['#78350F', 'గోధుమ మచ్చలు', 'brown spots'], ['scissors', 'ఆకుల్లో రంధ్రాలు', 'holes in leaves'], ['#E2E8F0', 'తెల్ల పొడి', 'white powder'], ['leaf', 'జిగట, ముడుచుకున్న ఆకులు', 'sticky curled leaves']],
            dis: {
                paddy: { n: 'గోధుమ మచ్చ తెగులు (వరి)', what: 'వరి ఆకులపై గోధుమ రంగు మచ్చలు కలిగించే శిలీంధ్ర తెగులు. నేలలో పొటాష్ తక్కువగా ఉన్నప్పుడు వస్తుంది.', steps: [['flask', 'లీటరు నీటికి 2 గ్రా. మాంకోజెబ్ పిచికారీ చేయండి'], ['clock', 'ఉదయం 11 లోపు స్ప్రే చేయండి, ఎండలో వద్దు'], ['refresh', 'మచ్చలు తగ్గకపోతే 10 రోజుల తర్వాత మళ్లీ వేయండి'], ['leaf', 'నేల బలం తక్కువైతే పొటాష్ (MOP) వేయండి']] },
                tomato: { n: 'టమాట ఆకు మాడు తెగులు', what: 'తేమ, వర్షపు వాతావరణంలో ముందుగా కింది ఆకులపై నల్ల వలయాలు కనిపించి పైకి వ్యాపిస్తాయి.', steps: [['scissors', 'తెగులు సోకిన కింది ఆకులను కోసి కాల్చేయండి'], ['flask', 'లీటరు నీటికి 2 గ్రా. క్లోరోథలోనిల్ స్ప్రే చేయండి'], ['wind', 'గాలి ఆడేలా మొక్కల మధ్య దూరం ఉంచండి'], ['drop', 'ఆకులపై కాకుండా మొక్క మొదట్లో నీరు పోయండి']] },
                cotton: { n: 'పత్తి పేనుబంక', what: 'ఆకుల కింది భాగంలో చిన్న పురుగులు చేరి రసం పీల్చి ఆకులను ముడుచుకునేలా చేసి జిగటను వదులుతాయి.', steps: [['flask', 'లీటరు నీటికి 0.5 మి.లీ. ఇమిడాక్లోప్రిడ్ స్ప్రే చేయండి'], ['leaf', 'లేదా 5% వేప గింజల కషాయం (NSKE) వాడండి'], ['search', 'ప్రతి వారం ఆకుల కింది భాగాన్ని పరిశీలించండి']] },
                yellow: { n: 'పసుపు ఆకులు (నత్రజని లోపం)', what: 'పాత ఆకులు లేత పసుపు రంగులోకి మారడం అంటే పంటకు నత్రజని అవసరం ఉందని అర్థం.', steps: [['leaf', 'ఎకరానికి సుమారు 20 కిలోల యూరియా వేయండి'], ['drop', 'భారీ వర్షానికి ముందు కాకుండా తడి నేలలో వేయండి'], ['search', 'ఈనెలు ఆకుపచ్చగా ఉంటే జింక్ లేదా ఐరన్ లోపం చూడండి']] },
                mildew: { n: 'బూడిద తెగులు', what: 'వేడి పగలు, చల్లని రాత్రులలో ఆకులపై తెల్లని పొడి కప్పి మొక్కను బలహీనపరుస్తుంది.', steps: [['flask', 'లీటరు నీటికి 3 గ్రా. నీటిలో కరిగే గంధకం స్ప్రే చేయండి'], ['scissors', 'ఎక్కువగా సోకిన ఆకులను తొలగించండి'], ['wind', 'మొక్కలు దట్టంగా ఉండకుండా ఆకులు పొడిగా ఉంచండి']] },
                worm: { n: 'ఆకు తినే గొంగళి పురుగు', what: 'ఆకులలో రంధ్రాలు మరియు ఆకుపచ్చ విసర్జన రాత్రిపూట పురుగులు తింటున్నాయని చూపుతాయి.', steps: [['search', 'సాయంత్రం వేళ తనిఖీ చేసి తక్కువగా ఉంటే ఏరివేయండి'], ['leaf', '5% వేప గింజల కషాయం పిచికారీ చేయండి'], ['shield', 'పురుగులను గుర్తించడానికి లింగాకర్షక బుట్టలు పెట్టండి']] },
                healthy: { n: 'ఆరోగ్యకరమైన ఆకు', what: 'ఎలాంటి తెగులు సంకేతం లేదు. ఆకుల కింది భాగాన్ని గమనిస్తూ ఉండండి.', steps: [['search', 'వారానికోసారి ఆకుల కింద తనిఖీ చేయండి'], ['drop', 'సాయంత్రం ఆలస్యంగా ఆకులు తడవకుండా చూడండి'], ['leaf', 'సమతుల్య ఎరువులు కొనసాగించండి']] }
            },
            sch: {
                pmkisan: { n: 'PM-KISAN', k: 'సంవత్సరానికి ₹6,000', sub: 'నేరుగా మీ బ్యాంకు ఖాతాకు ₹2,000 చొప్పున 3 విడతలు', end: 'ఏడాది పొడవునా అందుబాటులో', endNote: 'ఏప్రిల్–జూలై, ఆగస్టు–నవంబర్, డిసెంబర్–మార్చిలో జమ అవుతాయి', elig: ['సాగు భూమి కలిగి ఉండాలి', 'ఆధార్ బ్యాంకు ఖాతాతో లింక్ అయి ఉండాలి', 'eKYC పూర్తి చేసి ఉండాలి'], docs: ['ఆధార్ కార్డు', 'భూమి పత్రాలు', 'బ్యాంకు పాస్‌బుక్'], apply: 'pmkisan.gov.in లేదా సమీప CSC లో నమోదు చేయండి. ఆదాయపు పన్ను చెల్లింపుదారులు అర్హులు కారు.' },
                pmfby: { n: 'PMFBY పంట బీమా', k: 'పంట నష్టానికి బీమా రక్షణ', sub: 'బీమా మొత్తంలో ఖరీఫ్‌కు 2% లేదా రబీకి 1.5% మాత్రమే చెల్లించండి', end: 'సీజన్ గడువుకు ముందే', endNote: 'సాధారణ చివరి తేదీలు: జూలై 31 (ఖరీఫ్), డిసెంబర్ 31 (రబీ). బ్యాంక్/CSC లో నిర్ధారించండి.', elig: ['నోటిఫైడ్ పంట వేసే ఏ రైతైనా', 'రుణ రైతులను బ్యాంకు నమోదు చేస్తుంది', 'పంట నష్టాన్ని 72 గంటల్లో తెలియజేయాలి'], docs: ['ఆధార్ కార్డు', 'భూమి లేదా సాగు ధృవీకరణ పత్రం', 'బ్యాంకు పాస్‌బుక్'], apply: 'విత్తన సీజన్ ముగియకముందే మీ బ్యాంకు, CSC లేదా pmfby.gov.in ద్వారా దరఖాస్తు చేయండి.' },
                kcc: { n: 'కిసాన్ క్రెడిట్ కార్డు (KCC)', k: '4% వడ్డీతో వ్యవసాయ రుణం', sub: 'సకాలంలో చెల్లిస్తే ₹3 లక్షల వరకు 4% వడ్డీకి; ₹1.6 లక్షల వరకు హామీ లేకుండా', end: 'ఏడాది పొడవునా అందుబాటులో', endNote: 'సకాలంలో చెల్లిస్తూ ప్రతి సంవత్సరం పునరుద్ధరించండి', elig: ['రైతులు, కౌలు రైతులు మరియు భాగస్వామ్య సాగుదారులు', 'పశుపోషణ మరియు మత్స్య రైతులు', 'భూమి లేదా కౌలు ఆధారం'], docs: ['ఆధార్ కార్డు', 'భూమి లేదా కౌలు పత్రం', 'పాస్‌పోర్ట్ ఫోటో'], apply: 'సమీపంలోని ఏదైనా బ్యాంకు శాఖ లేదా సహకార సంఘాన్ని సంప్రదించండి.' }
            },
            knTag: 'ICAR గైడ్',
            kn: {
                sowing: { t: 'విత్తన లోతు', d: 'వరి 2 సెం.మీ., గోధుమ 4–5 సెం.మీ. లోతులో విత్తండి.', m: ['గోధుమ 4–5 సెం.మీ.', 'వరి 2 సెం.మీ.', '15% విత్తన పొదుపు'] },
                pest: { t: 'స్ప్రే నియమాలు', d: 'ఉదయం లేదా సాయంత్రం మాత్రమే స్ప్రే చేయండి; రెండు స్ప్రేల మధ్య 7 రోజుల విరామం ఉంచండి.', m: ['ఉదయం / సాయంత్రం', 'ఖచ్చితమైన మోతాదు', '7 రోజుల విరామం'] },
                drip: { t: '45% నీరు ఆదా చేయండి', d: 'గడ్డి మల్చింగ్ మరియు డ్రిప్ సాగుతో నీరు ఆదా అవుతుంది, కలుపు తగ్గుతుంది.', m: ['45% నీటి పొదుపు', 'తక్కువ కలుపు', 'అధిక దిగుబడి'] }
            }
        },
        hi: {
            crops: { Paddy: 'धान', Wheat: 'गेहूं', Tomato: 'टमाटर', Sugarcane: 'गन्ना', Cotton: 'कपास', Soybean: 'सोयाबीन', Chickpea: 'चना', Groundnut: 'मूंगफली', Millets: 'मोटे अनाज', Pulses: 'दालें' },
            stages: ['बुवाई आधार', 'वानस्पतिक', 'फूल अवस्था'],
            fn: { Urea: 'यूरिया · नाइट्रोजन', DAP: 'DAP · फॉस्फोरस', MOP: 'MOP · पोटाश' },
            fnShort: { Urea: 'यूरिया', DAP: 'DAP', MOP: 'MOP' },
            npkEye: 'NPK स्तर', npkTitle: 'पोषक तत्व विवरण',
            acUnit: 'एकड़', kgUnit: 'किग्रा', left: 'बचा है', tipLabel: 'सुझाव',
            overBud: (diff, item) => `बजट से ₹${diff} अधिक। पहले ${item} खरीदें और बाकी अगली खुराक में डालें।`,
            priceNote: 'अनुमानित बाज़ार भाव (यूरिया ₹6, DAP ₹27, MOP ₹34/किग्रा)। स्थानीय दर जांचें।',
            tips: {
                Paddy: [
                    'रोपाई से पहले DAP और MOP को मिट्टी में अच्छी तरह मिलाएं।',
                    'यूरिया डालने के लिए खेत में 2–3 सेमी पानी बनाए रखें।',
                    'फूल आने से पहले नम मिट्टी में यूरिया और MOP डालें।'
                ],
                Wheat: [
                    'बुवाई के समय बीज के नीचे DAP और MOP की बेसल खुराक डालें।',
                    '21वें दिन की सिंचाई के बाद यूरिया की टॉप-ड्रेसिंग करें।',
                    'बाली निकलने से पहले सिंचाई के बाद यूरिया और MOP डालें।'
                ],
                Tomato: [
                    'रोपाई से पहले क्यारी में 4 टन गोबर खाद के साथ DAP और MOP मिलाएं।',
                    'पौधों के पास यूरिया डालकर हल्की सिंचाई करें।',
                    'फूल आने पर फल सेटिंग के लिए यूरिया, MOP और बोरॉन डालें।'
                ]
            },
            soils: { Alluvial: 'दोमट मिट्टी', Black: 'काली मिट्टी', 'Red Sandy': 'लाल रेतीली' },
            qw: 'त्वरित मौसम',
            presets: { sunny: 'धूप', cloudy: 'बादल', rainy: 'बारिश' },
            tempLbl: ['ठंडा', 'गर्म', 'बहुत गर्म'],
            rainLbl: ['कम संभावना', 'संभावना है', 'ज़्यादा संभावना'],
            rainShort: ['कम', 'संभावित', 'अधिक'],
            phLbl: ['अम्लीय · चूना मिलाएं', 'संतुलित · फसलों के लिए उत्तम', 'क्षारीय · जिप्सम मिलाएं'],
            phShort: ['अम्लीय', 'संतुलित', 'क्षारीय'],
            verdicts: {
                stop: 'छिड़काव रोकें — जल्द बारिश होने की संभावना है।',
                hot: 'अभी बहुत गर्मी है — शाम 5 बजे के बाद छिड़काव करें।',
                mild: 'हल्की बौछारें संभव हैं — सुबह जल्दी छिड़काव करें।',
                ok: 'आज छिड़काव सुरक्षित है। सुबह 11 बजे से पहले करें।'
            },
            rainTimes: {
                high: '18 घंटे में बारिश संभव है। स्प्रे और खाद सूखा रखें।',
                mid: 'इस सप्ताह हल्की बारिश हो सकती है।',
                low: 'इस सप्ताह मौसम शुष्क रहेगा। सामान्य सिंचाई करें।'
            },
            fertTimes: {
                high: 'बारिश रुकने के 2 दिन बाद खाद डालें।',
                hot: 'शाम को हल्की सिंचाई के साथ डालें।',
                ok: 'सुबह जल्दी जब मिट्टी में नमी हो तब डालें।'
            },
            locNoSup: 'लोकेशन समर्थित नहीं है। नीचे मान दर्ज करें।',
            locFinding: 'आपकी लोकेशन खोजी जा रही है…',
            locLive: 'लाइव सैटेलाइट और मौसम',
            locData: 'नमूना खेत डेटा दिखाया जा रहा है',
            locBlocked: 'लोकेशन ब्लॉक है। नीचे मान दर्ज करें।',
            disEmpty: 'मिलान नहीं हो सका। ऊपर लक्षण चुनें या फोटो अपलोड करें।',
            photoTag: 'फोटो जांच', sampleTag: 'नमूना परिणाम', descTag: 'आपके विवरण से',
            disFoot: 'यह केवल त्वरित मार्गदर्शन है। गंभीर प्रकोप के लिए स्थानीय कृषि अधिकारी से सलाह लें।',
            sym: [['#EAB308', 'पीली पत्तियां', 'yellow leaves'], ['#78350F', 'भूरे धब्बे', 'brown spots'], ['scissors', 'पत्ती में छेद', 'holes in leaves'], ['#E2E8F0', 'सफ़ेद पाउडर', 'white powder'], ['leaf', 'चिपचिपी, मुड़ी पत्तियां', 'sticky curled leaves']],
            dis: {
                paddy: { n: 'भूरा धब्बा रोग (धान)', what: 'फफूंद जनित रोग जिससे धान की पत्तियों पर भूरे अंडाकार धब्बे बनते हैं। पोटाश की कमी वाली मिट्टी में अधिक होता है।', steps: [['flask', 'मैंकोज़ेब 2 ग्राम प्रति लीटर पानी में छिड़कें'], ['clock', 'सुबह 11 बजे से पहले छिड़कें, तेज धूप में नहीं'], ['refresh', 'धब्बे बढ़ें तो 10 दिन बाद दोबारा छिड़कें'], ['leaf', 'मिट्टी कमजोर हो तो पोटाश (MOP) डालें']] },
                tomato: { n: 'टमाटर झुलसा रोग', what: 'नमी वाले मौसम में पहले निचली पत्तियों पर गहरे घेरे दिखते हैं, फिर ऊपर फैलते हैं।', steps: [['scissors', 'सबसे नीचे की संक्रमित पत्तियां काटकर जला दें'], ['flask', 'क्लोरोथैलोनिल 2 ग्राम प्रति लीटर छिड़कें'], ['wind', 'हवा के लिए पौधों के बीच दूरी रखें'], ['drop', 'पत्तियों पर नहीं, जड़ के पास पानी दें']] },
                cotton: { n: 'कपास माहू (चेपा)', what: 'छोटे रस चूसने वाले कीड़े पत्तियों के नीचे जमा होकर उन्हें मोड़ देते हैं और चिपचिपापन छोड़ते हैं।', steps: [['flask', 'इमिडाक्लोप्रिड 0.5 मिली प्रति लीटर छिड़कें'], ['leaf', 'या 5% नीम बीज अर्क (NSKE) का उपयोग करें'], ['search', 'हर सप्ताह पत्तियों के नीचे जांच करें']] },
                yellow: { n: 'पीली पत्तियां (नाइट्रोजन की कमी)', what: 'पुरानी पत्तियों का हल्का पीला पड़ना आमतौर पर नाइट्रोजन की कमी दर्शाता है।', steps: [['leaf', 'लगभग 20 किग्रा प्रति एकड़ यूरिया टॉप-ड्रेस करें'], ['drop', 'नम मिट्टी में डालें, भारी बारिश से पहले नहीं'], ['search', 'यदि नसें हरी रहें तो जिंक या आयरन जांचें']] },
                mildew: { n: 'चूर्णिल आसिता (सफ़ेद फफूंद)', what: 'गर्म दिन और ठंडी रातों में पत्तियों पर सफ़ेद पाउडर जम जाता है और पौधा कमजोर होता है।', steps: [['flask', 'घुलनशील सल्फर 3 ग्राम प्रति लीटर छिड़कें'], ['scissors', 'ज़्यादा ढकी हुई पत्तियां हटा दें'], ['wind', 'पौधों की भीड़ कम करें और पत्तियां सूखी रखें']] },
                worm: { n: 'पत्ती खाने वाली सुंडी', what: 'कटे-फटे छेद और हरा मल दिखाते हैं कि सुंडी ज्यादातर रात में पत्तियां खा रही है।', steps: [['search', 'शाम को जांचें और कम हों तो हाथ से चुन लें'], ['leaf', '5% नीम बीज अर्क छिड़कें'], ['shield', 'पतंगों को पकड़ने के लिए फेरोमोन ट्रैप लगाएं']] },
                healthy: { n: 'स्वस्थ पत्ती', what: 'रोग का कोई स्पष्ट संकेत नहीं है। पत्तियों के निचले हिस्से पर नजर रखें।', steps: [['search', 'हर सप्ताह पत्तियों के नीचे जांच करें'], ['drop', 'देर शाम पत्तियों को गीला करने से बचें'], ['leaf', 'खाद को संतुलित रखें']] }
            },
            sch: {
                pmkisan: { n: 'PM-KISAN', k: '₹6,000 प्रति वर्ष', sub: 'सीधे आपके बैंक खाते में ₹2,000 की 3 किस्तें', end: 'पूरे वर्ष खुला', endNote: 'भुगतान अप्रैल–जुलाई, अगस्त–नवंबर और दिसंबर–मार्च में आते हैं', elig: ['कृषि योग्य भूमि के मालिक हों', 'आधार बैंक खाते से लिंक हो', 'eKYC पूरा हो'], docs: ['आधार', 'भूमि अभिलेख', 'बैंक पासबुक'], apply: 'pmkisan.gov.in या नजदीकी CSC पर पंजीकरण करें। आयकर दाता पात्र नहीं हैं।' },
                pmfby: { n: 'PMFBY फसल बीमा', k: 'फसल नुकसान का बीमा कवर', sub: 'बीमा राशि का केवल 2% (खरीफ) या 1.5% (रबी) भुगतान करें', end: 'सीजन की अंतिम तिथि से पहले', endNote: 'सामान्य अंतिम तिथियां: 31 जुलाई (खरीफ), 31 दिसंबर (रबी)। बैंक या CSC से पुष्टि करें।', elig: ['अधिसूचित फसल उगाने वाला कोई भी किसान', 'ऋणी किसान बैंक द्वारा स्वतः जुड़ते हैं', '72 घंटे के भीतर नुकसान की रिपोर्ट करें'], docs: ['आधार', 'भूमि या बुवाई प्रमाणपत्र', 'बैंक पासबुक'], apply: 'बुवाई सीजन समाप्त होने से पहले बैंक, CSC या pmfby.gov.in से आवेदन करें।' },
                kcc: { n: 'किसान क्रेडिट कार्ड (KCC)', k: '4% ब्याज पर कृषि ऋण', sub: 'समय पर चुकाने पर ₹3 लाख तक 4% ब्याज; ₹1.6 लाख तक बिना गारंटी', end: 'पूरे वर्ष खुला', endNote: 'समय पर भुगतान कर हर वर्ष नवीनीकरण करें', elig: ['किसान, बटाईदार और पट्टेदार किसान', 'पशुपालन और मत्स्य किसान', 'भूमि या पट्टे का प्रमाण'], docs: ['आधार', 'भूमि या पट्टा प्रमाणपत्र', 'पासपोर्ट फोटो'], apply: 'किसी भी बैंक शाखा या सहकारी समिति में जाएं।' }
            },
            knTag: 'ICAR गाइड',
            kn: {
                sowing: { t: 'बुवाई की गहराई', d: 'धान 2 सेमी, गेहूं 4–5 सेमी गहराई पर बोएं।', m: ['गेहूं 4–5 सेमी', 'धान 2 सेमी', '15% बीज बचत'] },
                pest: { t: 'छिड़काव नियम', d: 'सुबह या शाम को छिड़काव करें और दो स्प्रे के बीच 7 दिन का अंतर रखें।', m: ['सुबह / शाम', 'सटीक मात्रा', '7 दिन अंतर'] },
                drip: { t: '45% पानी बचाएं', d: 'पुआल मल्चिंग और ड्रिप सिंचाई से पानी बचता है और खरपतवार कम होते हैं।', m: ['45% पानी बचत', 'कम खरपतवार', 'अधिक उपज'] }
            }
        }
    };

    const u = k => (U[lang] && U[lang][k]) || U.en[k];
    const l = () => L[lang] || L.en;
    const esc = x => String(x).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

    let sessionUser = null;
    try {
        const qs = new URLSearchParams(location.search);
        if (qs.get('guest') === '1') {
            sessionUser = { name: 'Guest Farmer', role: 'guest' };
            localStorage.setItem('agriveda_user', JSON.stringify(sessionUser));
            localStorage.removeItem('agriveda_token');
            localStorage.removeItem('aa-lang-manual');
        } else {
            const rawU = localStorage.getItem('agriveda_user');
            sessionUser = rawU ? JSON.parse(rawU) : null;
        }
    } catch { sessionUser = null; }
    if (!sessionUser || !sessionUser.name) {
        location.replace('login.html');
        return;
    }

    let initialLang = 'en';
    try {
        const manualLang = localStorage.getItem('aa-lang-manual');
        const prefLang = sessionUser?.lang;
        if (manualLang && T[manualLang]) initialLang = manualLang;
        else if (prefLang && T[prefLang]) initialLang = prefLang;
    } catch { }

    let lang = initialLang;
    let on = navigator.onLine !== false ? 1 : 0;
    let spk = 0;
    let pk = 'leaf';
    let cq = null;
    let view = 'dashboard';
    let tab = 'disease';
    const sel = { vq: null };

    const HASH_MAP = {
        '': 'dashboard', dashboard: 'dashboard', voice: 'voice', disease: 'disease',
        soil: 'soil', fert: 'fert', fertilizer: 'fert', scheme: 'scheme', schemes: 'scheme',
        know: 'know', handbook: 'know', about: 'about'
    };

    const VIEW_HASH = {
        dashboard: '#dashboard', voice: '#voice', disease: '#disease',
        soil: '#soil', fert: '#fertilizer', scheme: '#schemes', know: '#handbook', about: '#about'
    };

    const match = q => {
        const s = q.toLowerCase().trim(), t = T[lang], lx = l(), F = SB.fert.crops;
        if (/^(hi|hello|hey|namaste|namaskaram|నమస్తే|నమస్కారం|नमस्ते|हेलो)\b/.test(s)) {
            return {
                tag: 'AgriVeda AI',
                a: lang === 'te'
                    ? 'నమస్కారం! ఆకు మచ్చలు, యూరియా మోతాదు, ఈరోజు వర్షం లేదా PM-KISAN గురించి అడగండి.'
                    : lang === 'hi'
                        ? 'नमस्ते! पत्ती के धब्बे, यूरिया की मात्रा, आज की बारिश या PM-KISAN के बारे में पूछें।'
                        : 'Namaste! Ask me about paddy spots, urea dose, spraying today, or PM-KISAN.'
            };
        }
        if (/cotton|aphid|పత్తి|कपास/.test(s)) return { tag: lx.dis.cotton.n, a: lx.dis.cotton.steps[0][1] };
        if (/tomato|blight|టమాట|टमाटर/.test(s)) return { tag: lx.dis.tomato.n, a: lx.dis.tomato.steps[1][1] };
        if (/pmfby|insur|crop cover|బీమా|बीमा/.test(s)) return { tag: lx.sch.pmfby.n, a: lx.sch.pmfby.sub };
        if (/kcc|loan|credit|రుణ|ऋण|कर्ज/.test(s)) return { tag: lx.sch.kcc.n, a: lx.sch.kcc.sub };
        if (/pm|kisan|scheme|పథక|योजना|₹/.test(s)) return { tag: lx.sch.pmkisan.n, a: t.pk.scheme.a };
        if (/urea|dap|mop|npk|fert|manure|ఎరువ|खाद|यूरिया/.test(s)) {
            const c = /wheat|గోధుమ|गेहूं/.test(s) ? 'Wheat' : /tomato|టమాట|टमाटर/.test(s) ? 'Tomato' : 'Paddy';
            return {
                tag: `NPK · ${lx.crops[c]}`,
                a: lang === 'te'
                    ? `${lx.crops[c]}: నాటేటప్పుడు DAP ${F[c].d} కిలోలు, పైపాటుగా యూరియా ${F[c].u1} కిలోలు/ఎకరాకు వేయండి. ${lx.tips[c]}`
                    : lang === 'hi'
                        ? `${lx.crops[c]}: बुवाई पर DAP ${F[c].d} किग्रा, टॉप-ड्रेसिंग में यूरिया ${F[c].u1} किग्रा/एकड़ डालें। ${lx.tips[c]}`
                        : `${c}: DAP ${F[c].d}kg/ac at planting, Urea ${F[c].u1}kg/ac top-dress. ${lx.tips[c]}`
            };
        }
        if (/rain|weather|soil|spray today|gps|temperature|వర్ష|వాతావరణ|मौसम|बारिश|मिट्टी/.test(s)) return { tag: T[lang].bs, a: t.pk.soil.a };
        if (/sow|seed|depth|విత్తన|बीज|बुवाई/.test(s)) return { tag: lx.knTag, a: lx.kn.sowing.d };
        if (/drip|mulch|water|irrigat|నీరు|सिंचाई|पानी/.test(s)) return { tag: lx.knTag, a: lx.kn.drip.d };
        if (/spot|leaf|pest|paddy|rice|yellow|వరి|ఆకు|धान|पत्ती|रोग|తెగు/.test(s)) return { tag: T[lang].kl, a: t.pk.leaf.a };
        return {
            tag: lx.knTag,
            a: lang === 'te'
                ? 'దీనికి ఆఫ్‌లైన్ సమాధానం లేదు. వరి మచ్చలు, యూరియా మోతాదు, ఈరోజు వర్షం, PM-KISAN లేదా విత్తన లోతు అని అడగండి.'
                : lang === 'hi'
                    ? 'इसके लिए अभी ऑफ़लाइन उत्तर सहेजा नहीं गया है। धान के धब्बे, यूरिया मात्रा, आज की बारिश, PM-KISAN या बुवाई गहराई पूछें।'
                    : 'No verified answer saved offline for this yet. Try: paddy spots, urea dose, rain today, PM-KISAN, sowing depth.'
        };
    };

    let uiReady = false;
    const tb = $('#themeBtn');
    const setTheme = t => {
        const d = t !== 'sun';
        R.dataset.theme = d ? 'dark' : 'sun';
        $('#themeIcon').setAttribute('href', d ? '#icon-sun' : '#icon-moon');
        $('#themeLabel').textContent = d ? T[lang].ts : T[lang].td;
        tb.setAttribute('aria-pressed', String(d));
        $('meta[name=theme-color]').content = d ? '#07120C' : '#F7F5EB';
        try { localStorage.setItem('aa-theme', R.dataset.theme); } catch (e) { }
        if (uiReady && view === 'tool' && (tab === 'soil' || tab === 'fert' || tab === 'disease')) renderOut();
    };
    let sv = null;
    try { sv = localStorage.getItem('aa-theme'); } catch (e) { }
    setTheme(sv === 'sun' ? 'sun' : 'dark');
    tb.addEventListener('click', () => setTheme(R.dataset.theme === 'dark' ? 'sun' : 'dark'));

    const appShell = $('#appShell'), sideToggle = $('#sidebarToggle');
    const setSidebarPinned = pinned => {
        if (!appShell || !sideToggle) return;
        appShell.classList.toggle('sidebar-pinned', !!pinned);
        sideToggle.setAttribute('aria-expanded', String(!!pinned));
        try { localStorage.setItem('aa-sidebar-pin', pinned ? '1' : '0'); } catch (e) { }
    };
    let sbSaved = null;
    try { sbSaved = localStorage.getItem('aa-sidebar-pin'); } catch (e) { }
    setSidebarPinned(sbSaved === '1');
    sideToggle?.addEventListener('click', () => {
        setSidebarPinned(!appShell.classList.contains('sidebar-pinned'));
    });

    const countRafMap = new WeakMap();
    const countUp = (el, targetValue, opts = {}) => {
        if (!el) return;
        const prevRaf = countRafMap.get(el);
        if (prevRaf) cancelAnimationFrame(prevRaf);
        const { duration = 480, from = 0, prefix = '', suffix = '', format = null } = opts;
        const fmtVal = val => format ? format(val) : `${prefix}${Math.round(val).toLocaleString('en-IN')}${suffix}`;
        const reduced = R.classList.contains('calm') || matchMedia('(prefers-reduced-motion: reduce)').matches;
        if (reduced || duration <= 0 || from === targetValue) {
            el.textContent = fmtVal(targetValue);
            countRafMap.delete(el);
            return;
        }
        const t0 = performance.now();
        const tick = now => {
            if (!el.isConnected) { countRafMap.delete(el); return; }
            const p = Math.min(1, (now - t0) / duration);
            const eased = 1 - Math.pow(1 - p, 3);
            const cur = from + (targetValue - from) * eased;
            el.textContent = fmtVal(cur);
            if (p < 1) {
                countRafMap.set(el, requestAnimationFrame(tick));
            } else {
                el.textContent = fmtVal(targetValue);
                countRafMap.delete(el);
            }
        };
        el.textContent = fmtVal(from);
        countRafMap.set(el, requestAnimationFrame(tick));
    };

    let appToastTimer = null;
    const showToast = message => {
        const el = $('#appToast');
        if (!el || !message) return;
        if (appToastTimer) clearTimeout(appToastTimer);
        el.textContent = message;
        el.hidden = false;
        appToastTimer = setTimeout(() => {
            el.hidden = true;
            el.textContent = '';
        }, 3800);
    };

    const moreBtn = $('#moreNavBtn'), moreDrawer = $('#moreDrawer'), moreBackdrop = $('#moreBackdrop'), moreClose = $('#moreClose');
    const setMoreOpen = open => {
        if (!moreDrawer || !moreBackdrop || !moreBtn) return;
        moreDrawer.hidden = !open;
        moreBackdrop.hidden = !open;
        moreBtn.setAttribute('aria-expanded', String(open));
        if (open) moreClose?.focus();
    };
    moreBtn?.addEventListener('click', () => setMoreOpen(moreDrawer.hidden));
    moreClose?.addEventListener('click', () => { setMoreOpen(false); moreBtn?.focus(); });
    moreBackdrop?.addEventListener('click', () => setMoreOpen(false));

    let sbText = '';
    let sbSpeakText = '';
    const escDisIcon = {
        paddy: () => assetIcon('icon-leaf.webp', 'leaf', true),
        tomato: () => assetIcon('icon-leaf.webp', 'leaf', true),
        cotton: () => uiIcon('alert'),
        yellow: () => uiIcon('alert'),
        mildew: () => uiIcon('leaf'),
        worm: () => uiIcon('scissors'),
        healthy: () => uiIcon('check')
    };
    const DIS_SEV = { paddy: 55, tomato: 45, cotton: 35, yellow: 30, mildew: 40, worm: 50, healthy: 5 };
    const DIS_CONF = { paddy: 88, tomato: 84, cotton: 80, yellow: 72, mildew: 78, worm: 75, healthy: 90 };

    const dmatch = q => {
        const s = q.toLowerCase();
        return /tomato|blight|టమాట|टमाटर/.test(s) ? 'tomato' : /cotton|aphid|curl|sticky|పత్తి|कपास/.test(s) ? 'cotton' : /yellow|పసుపు|पीला|पीली/.test(s) ? 'yellow' : /white|powder|mildew|తెల్ల|सफ़ेद/.test(s) ? 'mildew' : /hole|eaten|caterpillar|worm|రంధ్ర|छेद/.test(s) ? 'worm' : /spot|brown|paddy|rice|వరి|మచ్చ|धान|धब्बे/.test(s) ? 'paddy' : null;
    };

    const SCH_META = {
        pmkisan: () => assetIcon('icon-scheme.webp', 'shield', false),
        pmfby: () => uiIcon('shield'),
        kcc: () => uiIcon('check')
    };
    const smatch = q => {
        const s = q.toLowerCase();
        const k = /pmfby|insur|crop cover|బీమా|बीमा/.test(s) ? 'pmfby' : /kcc|loan|credit|రుణ|ऋण|कर्ज/.test(s) ? 'kcc' : 'pmkisan';
        const d = l().sch[k];
        return {
            k,
            a: /date|last|deadline|end|when|చివరి|తేదీ|अंतिम|तिथि/.test(s) ? `${d.end}. ${d.endNote}` : /eligib|who|can i|అర్హ|पात्र/.test(s) ? `${d.elig.join(' · ')}` : `${d.k}. ${d.sub}.`
        };
    };

    const SOILC = { Alluvial: ['Paddy', 'Wheat', 'Sugarcane'], Black: ['Cotton', 'Soybean', 'Chickpea'], 'Red Sandy': ['Groundnut', 'Millets', 'Pulses'] };
    const SOIL_SWATCH = { Alluvial: '#8B5A2B', Black: '#27272A', 'Red Sandy': '#B45309' };
    const KN_ICON = {
        sowing: () => assetIcon('icon-crop.webp', 'leaf', true),
        pest: () => uiIcon('flask'),
        drip: () => uiIcon('drop')
    };
    const PR = { Urea: 6, DAP: 27, MOP: 34 };
    const FC = { Urea: '#E1F12E', DAP: '#FFB555', MOP: '#A86A3D' };

    const fmt = {
        temp: v => `${v}°C · ${l().tempLbl[v < 22 ? 0 : v >= 34 ? 2 : 1]}`,
        rain: v => `${v}% · ${l().rainShort[v >= 60 ? 2 : v >= 30 ? 1 : 0]}`,
        ph: v => `${v.toFixed(1)} · ${l().phShort[v < 5.5 ? 0 : v > 7.8 ? 2 : 1]}`,
        acres: v => `${v} ${l().acUnit}`,
        budget: v => '₹' + v.toLocaleString('en-IN')
    };

    const S = {
        health: null,
        disease: { mode: 'photo', resKey: 'paddy', sample: 1, img: null, info: '', loading: false, error: null, apiRes: null },
        soil: { soil: 'Alluvial', temp: 28, rain: 25, ph: 6.6, humidity: 65, wind: null, precipMm: null, lat: null, lon: null, landData: null, topCrops: null, mlLoading: false, prevCropPcts: {}, sparkRange: 'today', userAdjusted: false, noteKey: '', coords: '', ans: null, loading: false, error: null, apiRes: null },
        fert: { crop: 'Paddy', stage: 0, acres: 1, budget: 3000, prevTotal: null, ans: null, loading: false, error: null, apiRes: null },
        scheme: { open: 'pmkisan', ans: null, loading: false, error: null, apiRes: null },
        voice: { msgs: [] },
        know: { topic: 'sowing', ans: null, loading: false, error: null, apiRes: null }
    };

    const API_BASE = (window.AGRIVEDA_API_BASE || (location.protocol === 'file:' ? 'http://127.0.0.1:8000' : '')).replace(/\/$/, '');
    const apiUrl = p => `${API_BASE}${p}`;
    let apiReqSeq = 0;
    let mlCropTimer = null;
    let mlCropSeq = 0;

    const apiJson = async (path, opts = {}, timeoutMs = 45000) => {
        const ctl = new AbortController();
        const tid = setTimeout(() => ctl.abort(), timeoutMs);
        try {
            const res = await fetch(apiUrl(path), { ...opts, signal: ctl.signal });
            const txt = await res.text();
            let data = null;
            try { data = txt ? JSON.parse(txt) : null; } catch { data = null; }
            if (!res.ok) {
                const detail = (data && (data.detail || data.message)) || txt || `HTTP ${res.status}`;
                throw new Error(typeof detail === 'string' ? detail : JSON.stringify(detail));
            }
            if (!data || typeof data !== 'object') throw new Error('Invalid server response');
            return data;
        } finally {
            clearTimeout(tid);
        }
    };

    const apiHealth = () => apiJson('/api/health', { method: 'GET' }, 4000);
    const apiChat = (query, extra = {}) => apiJson('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            query,
            language: lang,
            lat: S.soil.lat ?? undefined,
            lon: S.soil.lon ?? undefined,
            soil_type: S.soil.soil,
            ph: S.soil.ph,
            geo_context: {
                lat: S.soil.lat ?? undefined,
                lon: S.soil.lon ?? undefined,
                soil_type: S.soil.soil,
                ph: S.soil.ph,
                temperature: S.soil.temp,
                humidity: S.soil.humidity,
                rain_chance: S.soil.rain
            },
            force_offline: !on,
            ...extra
        })
    });
    const apiChatUpload = (fileOrBlob, query, filename = 'leaf.jpg') => {
        const fd = new FormData();
        fd.append('image', fileOrBlob, filename);
        fd.append('query', query);
        if (S.soil.lat !== null && S.soil.lon !== null) {
            fd.append('lat', String(S.soil.lat));
            fd.append('lon', String(S.soil.lon));
        }
        fd.append('force_offline', String(!on));
        return apiJson('/api/chat/upload', { method: 'POST', body: fd }, 60000);
    };
    const apiLand = (lat, lon) => apiJson(
        `/api/land?lat=${encodeURIComponent(lat)}&lon=${encodeURIComponent(lon)}&lang=${encodeURIComponent(lang)}&soil_type=${encodeURIComponent(S.soil.soil)}&ph=${encodeURIComponent(S.soil.ph)}`,
        { method: 'GET' },
        25000
    );
    const apiVoiceTranscribe = (audioBlob, ext = 'webm') => {
        const fd = new FormData();
        fd.append('file', audioBlob, `voice.${ext}`);
        fd.append('language', lang);
        return apiJson('/api/voice/transcribe', { method: 'POST', body: fd }, 25000);
    };
    const apiRecommendCrops = () => apiJson('/api/crops/recommend', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            temperature: S.soil.temp,
            humidity: S.soil.humidity,
            rain_chance: S.soil.rain,
            ph: S.soil.ph,
            soil_type: S.soil.soil,
            lat: S.soil.lat ?? undefined,
            lon: S.soil.lon ?? undefined
        })
    }, 8000);

    const refreshMlCrops = (delayMs = 0) => {
        if (mlCropTimer) clearTimeout(mlCropTimer);
        mlCropTimer = setTimeout(async () => {
            const seq = ++mlCropSeq;
            S.soil.mlLoading = true;
            try {
                const res = await apiRecommendCrops();
                if (seq !== mlCropSeq) return;
                if (Array.isArray(res?.top_crops) && res.top_crops.length) {
                    S.soil.topCrops = res.top_crops;
                }
            } catch {
                // retain previous topCrops cleanly if unreachable
            } finally {
                S.soil.mlLoading = false;
                if (view === 'tool' && tab === 'soil') renderOut();
            }
        }, delayMs);
    };

    const loadingText = () => lang === 'te' ? 'సమాధానం సిద్ధం చేస్తోంది...' : lang === 'hi' ? 'सलाह तैयार की जा रही है...' : 'Fetching AgriVeda advisory...';
    const renderLoading = (msg) => `<div class="agri-loading" role="status">${uiIcon('clock')} <span>${esc(msg || loadingText())}</span></div>`;
    const renderError = (msg) => `<div class="agri-err" role="alert">${uiIcon('alert')} <span>${esc(msg)}</span></div>`;

    const formatSafeRichText = str => esc(String(str || ''))
        .replace(/\*\*([^*\n]{1,120})\*\*/g, '<strong>$1</strong>')
        .replace(/\n+/g, '<br>');

    const renderAgriResponseCard = res => {
        if (!res || typeof res === 'string') return `<div class="agri-card"><div class="agri-direct">${formatSafeRichText(res || '')}</div></div>`;
        const steps = Array.isArray(res.action_steps) ? res.action_steps.slice(0, 3).filter(Boolean) : [];
        const metrics = res.key_metrics && typeof res.key_metrics === 'object' ? Object.entries(res.key_metrics).filter(([, v]) => v !== null && v !== undefined && String(v).trim() !== '') : [];
        const warn = typeof res.warning === 'string' && res.warning.trim() ? res.warning.trim() : '';
        const src = res.source_used || 'agriveda';
        return `<div class="agri-card">`
            + `<div class="agri-direct">${formatSafeRichText(res.direct_answer || '')}</div>`
            + (steps.length ? `<ol class="agri-steps">${steps.map((st, i) => `<li><span class="agri-step-n">${i + 1}</span><span>${formatSafeRichText(st)}</span></li>`).join('')}</ol>` : '')
            + (metrics.length ? `<div class="agri-metrics">${metrics.map(([k, v]) => `<span class="agri-metric-pill"><span>${esc(k)}:</span> ${esc(v)}</span>`).join('')}</div>` : '')
            + (warn ? `<div class="agri-warning" role="alert">${uiIcon('alert')} <span>${esc(warn)}</span></div>` : '')
            + `<div class="agri-source">${uiIcon('zap')} <span>${esc(src)}</span></div>`
            + `</div>`;
    };

    const agriToSpeechText = res => {
        if (!res) return '';
        if (typeof res === 'string') return res;
        const parts = [res.direct_answer || ''];
        if (Array.isArray(res.action_steps) && res.action_steps.length) parts.push(...res.action_steps.slice(0, 3));
        if (res.warning) parts.push(res.warning);
        return parts.filter(Boolean).join('. ');
    };

    const buildLandAgriResponse = (land, lx) => {
        const w = land?.weather || {};
        const sg = land?.soilgrids || {};
        const advs = Array.isArray(land?.advisories) ? land.advisories : [];
        const metrics = {};
        if (typeof w.temperature_2m === 'number') metrics.Temp = `${w.temperature_2m}°C`;
        if (typeof w.precipitation === 'number') metrics.Rain = `${w.precipitation} mm`;
        if (typeof w.precipitation_probability === 'number') metrics['Rain Chance'] = `${w.precipitation_probability}%`;
        if (typeof w.wind_speed_10m === 'number') metrics.Wind = `${w.wind_speed_10m} km/h`;
        if (typeof w.relative_humidity_2m === 'number') metrics.Humidity = `${w.relative_humidity_2m}%`;
        if (typeof sg.phh2o === 'number') metrics['Soil pH'] = String(sg.phh2o);
        const steps = advs.slice(0, 3).map(a => {
            if (a?.message) return String(a.message).trim();
            return `${a?.title || ''}${a?.detail ? ': ' + a.detail : ''}`.trim();
        }).filter(Boolean);
        const conciseDirect = advs.length && land?.weather
            ? advs.slice(0, 2).map(a => a?.message).filter(Boolean).join(' ')
            : (land?.land_summary || lx.locLive || lx.locData);
        return {
            direct_answer: conciseDirect,
            action_steps: steps.length ? steps : [lx.locLive || lx.locData],
            key_metrics: Object.keys(metrics).length ? metrics : null,
            warning: !land?.weather ? lx.locData : null,
            source_used: land?.weather ? 'Live Weather + ML Crop Model' : 'offline_sample'
        };
    };

    const ring = (p, c, sm) => `<div class="ring${sm ? ' sm' : ''}" style="--p:${p};--c:${c}" role="img" aria-label="${p}%"><b>${p}%</b></div>`;
    const getMlCropItems = (s, lx) => {
        if (Array.isArray(s.topCrops) && s.topCrops.length) {
            return s.topCrops.slice(0, 3).map(x => ({
                key: String(x.crop || ''),
                label: lx.crops[x.crop] || x.crop,
                pct: Math.min(100, Math.max(0, Math.round(Number(x.confidence_pct) || 0))),
                reason: typeof x.reason === 'string' ? x.reason.trim() : (typeof x.note === 'string' ? x.note.trim() : '')
            }));
        }
        const defaults = [68, 20, 12];
        return (SOILC[s.soil] || SOILC.Alluvial).slice(0, 3).map((c, i) => ({
            key: String(c),
            label: lx.crops[c] || c,
            pct: defaults[i] || 10,
            reason: ''
        }));
    };
    const buildRankedCropBarsHTML = (s, lx) => {
        const items = getMlCropItems(s, lx);
        const rows = items.map((it, i) => {
            const prevW = typeof s.prevCropPcts?.[it.key] === 'number' ? s.prevCropPcts[it.key] : 0;
            return `<div class="crop-rank-row${i === 0 ? ' is-top' : ''}" data-crop-key="${esc(it.key)}">
                <div class="crop-rank-top">
                    <div class="crop-rank-left">
                        <span class="crop-rank-badge">#${i + 1}</span>
                        <span class="crop-rank-name">${esc(it.label)}</span>
                    </div>
                    <b class="crop-rank-pct" data-target-pct="${it.pct}" data-prev-pct="${prevW}">${prevW}%</b>
                </div>
                <div class="crop-rank-track" role="progressbar" aria-valuenow="${it.pct}" aria-valuemin="0" aria-valuemax="100" aria-label="${esc(it.label)} ${it.pct}%">
                    <div class="crop-rank-fill" style="width:${prevW}%" data-target-w="${it.pct}"></div>
                </div>
                ${it.reason ? `<p class="crop-rank-reason">${esc(it.reason)}</p>` : ''}
            </div>`;
        }).join('');
        return `<div class="crop-rank-list">${rows}</div>`;
    };
    const buildRainSparklineHTML = (s, lx) => {
        const base = Math.min(100, Math.max(0, Number(s.rain) || 0));
        const hum = typeof s.humidity === 'number' ? Math.round(s.humidity) : 65;
        const w = s.landData?.weather;
        const smRaw = typeof w?.soil_moisture_0_to_1cm === 'number'
            ? Math.round(w.soil_moisture_0_to_1cm * 100)
            : Math.min(95, Math.max(12, Math.round(base * 0.55 + hum * 0.35)));
        const probLive = typeof w?.precipitation_probability === 'number' ? w.precipitation_probability : base;
        const clampP = v => Math.min(100, Math.max(4, Math.round(v)));
        const is3d = s.sparkRange === '3day';
        const pts = is3d ? [
            { lbl: lang === 'te' ? 'ఈరోజు' : lang === 'hi' ? 'आज' : 'Today', v: clampP(base) },
            { lbl: '+12h', v: clampP((base + probLive) * 0.5 + 8) },
            { lbl: lang === 'te' ? '2వ' : lang === 'hi' ? 'दिन 2' : 'Day 2', v: clampP(base * 0.72 + hum * 0.22 + (s.temp < 26 ? 12 : 4)) },
            { lbl: '+36h', v: clampP(base * 0.85 + 6) },
            { lbl: lang === 'te' ? '3వ' : lang === 'hi' ? 'दिन 3' : 'Day 3', v: clampP(base * 0.62 + hum * 0.16) }
        ] : [
            { lbl: lang === 'te' ? 'ఇప్పుడు' : lang === 'hi' ? 'अभी' : 'Now', v: clampP(base) },
            { lbl: '+3h', v: clampP(base * 0.88 + (hum - 50) * 0.25 + 6) },
            { lbl: '+6h', v: clampP(Math.max(base, probLive) * 0.96 + (s.temp < 28 ? 10 : 5)) },
            { lbl: '+9h', v: clampP(base * 0.76 + 8) },
            { lbl: '+12h', v: clampP(base * 0.64 + 4) }
        ];
        const padL = 36, padR = 16, wSvg = 320, topY = 30, botY = 98;
        const stepX = (wSvg - padL - padR) / (pts.length - 1);
        const coords = pts.map((pt, i) => ({
            x: +(padL + i * stepX).toFixed(1),
            y: +(botY - (pt.v / 100) * (botY - topY)).toFixed(1),
            v: pt.v,
            lbl: pt.lbl
        }));
        let lineD = `M ${coords[0].x} ${coords[0].y}`;
        for (let i = 0; i < coords.length - 1; i++) {
            const p0 = coords[i], p1 = coords[i + 1];
            const cx1 = +(p0.x + (p1.x - p0.x) * 0.45).toFixed(1);
            const cx2 = +(p1.x - (p1.x - p0.x) * 0.45).toFixed(1);
            lineD += ` C ${cx1} ${p0.y}, ${cx2} ${p1.y}, ${p1.x} ${p1.y}`;
        }
        const areaD = `${lineD} L ${coords[coords.length - 1].x} ${botY} L ${coords[0].x} ${botY} Z`;
        let peakIdx = 0;
        let lowIdx = 0;
        for (let i = 1; i < coords.length; i++) {
            if (coords[i].v > coords[peakIdx].v) peakIdx = i;
            if (coords[i].v < coords[lowIdx].v) lowIdx = i;
        }
        const pkPt = coords[peakIdx];
        const peakLbl = T[lang]?.sparkPeak || 'Peak';
        const moistLbl = T[lang]?.sparkMoisture || 'Soil moisture';
        const humLbl = T[lang]?.sparkHum || 'Humidity';
        const isSun = R.dataset.theme === 'sun';
        const spStroke = isSun ? '#1E6B43' : '#10B981';
        const gradId = `sparkGrad-${s.sparkRange}-${view === 'tool' ? 't' : 'd'}-${isSun ? 's' : 'k'}`;
        const midY = +((topY + botY) / 2).toFixed(1);
        const yAxis = [
            { y: topY, txt: '100%' },
            { y: midY, txt: '50%' },
            { y: botY, txt: '0%' },
        ].map(row =>
            `<line x1="${padL}" y1="${row.y}" x2="${wSvg - padR}" y2="${row.y}" stroke="var(--border-subtle)" stroke-dasharray="3 3" stroke-width="1"/>
             <text x="${padL - 6}" y="${row.y + 3}" text-anchor="end" fill="var(--text-muted)" font-size="9.5" font-weight="700">${row.txt}</text>`
        ).join('');
        // Highlight optimal lowest-rain spray window band derived from plotted data
        const optIndices = coords.map((c, idx) => (c.v < 35 ? idx : -1)).filter(idx => idx >= 0);
        const bandStartIdx = optIndices.length ? optIndices[0] : lowIdx;
        const bandEndIdx = optIndices.length ? optIndices[optIndices.length - 1] : lowIdx;
        const bandX1 = Math.max(padL, coords[bandStartIdx].x - (bandStartIdx === bandEndIdx ? stepX * 0.42 : stepX * 0.25));
        const bandX2 = Math.min(wSvg - padR, coords[bandEndIdx].x + (bandStartIdx === bandEndIdx ? stepX * 0.42 : stepX * 0.25));
        const bandW = Math.max(36, +(bandX2 - bandX1).toFixed(1));
        const bandCenter = +(bandX1 + bandW / 2).toFixed(1);
        const isGood = pkPt.v < 45 && s.temp < 36;
        const sprayStatusLbl = lang === 'te' ? (isGood ? 'మంచిది' : 'నివారించండి') : lang === 'hi' ? (isGood ? 'उपयुक्त' : 'टालें') : (isGood ? 'Good' : 'Avoid');
        const bestTimeLbl = lang === 'te' ? 'స్ప్రేకి అనువైన సమయం' : lang === 'hi' ? 'छिड़काव का उत्तम समय' : 'Best time to spray';
        const bandHtml = isGood || optIndices.length
            ? `<rect x="${bandX1.toFixed(1)}" y="${topY}" width="${bandW}" height="${botY - topY}" rx="6" fill="${isSun ? 'rgba(30, 107, 67, 0.12)' : 'rgba(16, 185, 129, 0.14)'}"/>
               <text x="${Math.min(wSvg - padR - 44, Math.max(padL + 44, bandCenter))}" y="${topY + 12}" text-anchor="middle" fill="${spStroke}" font-size="9" font-weight="800">${esc(bestTimeLbl)}</text>`
            : '';
        const xLabels = coords.map(c =>
            `<text x="${c.x}" y="116" text-anchor="middle" fill="var(--text-muted)" font-size="9.5" font-weight="700">${esc(c.lbl)}</text>`
        ).join('');
        const dots = coords.map((c, i) =>
            `<circle class="spark-pt" tabindex="0" role="button" data-sp-lbl="${esc(c.lbl)}" data-sp-val="${c.v}%" aria-label="${esc(`${c.lbl}: ${c.v}%`)}" cx="${c.x}" cy="${c.y}" r="${i === peakIdx ? 4.8 : 3.4}" fill="${i === peakIdx ? spStroke : 'var(--bg-surface)'}" stroke="${spStroke}" stroke-width="2"/>`
        ).join('');
        const statusFill = isGood ? (isSun ? '#12372A' : '#77D99A') : '#DC2626';
        return `<div class="spark-wrap">
        <div class="spark-tooltip" role="status" hidden></div>
        <div class="spark-status-row"><span class="spark-status-pill ${isGood ? 'is-good' : 'is-avoid'}">${esc(sprayStatusLbl)} · ${esc(`${peakLbl} ${pkPt.v}%`)}</span></div>
        <svg class="spark-svg" viewBox="0 0 320 124" role="img" aria-label="${esc(`${sprayStatusLbl}: ${peakLbl} ${pkPt.v}%`)}">
            <defs><linearGradient id="${gradId}" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="${spStroke}" stop-opacity="${isSun ? '0.24' : '0.32'}"/><stop offset="100%" stop-color="${spStroke}" stop-opacity="0.02"/></linearGradient></defs>
            ${bandHtml}
            ${yAxis}
            ${xLabels}
            <path d="${areaD}" fill="url(#${gradId})"/>
            <path d="${lineD}" fill="none" stroke="${spStroke}" stroke-width="2.6" stroke-linecap="round"/>
            ${dots}
            <circle cx="${pkPt.x}" cy="${pkPt.y}" r="6" fill="none" stroke="${statusFill}" stroke-width="1.5" opacity="0.55" pointer-events="none"/>
        </svg>
        <div class="spark-meta-row">
            <span>${esc(moistLbl)}: <strong>${smRaw}%</strong></span>
            <span>${esc(humLbl)}: <strong>${hum}%</strong></span>
        </div>
        </div>`;
    };

    const buildSoilCrossSectionSVG = (soilKey, lx) => {
        const pal = {
            Alluvial: { top: '#6D4C2F', mid: '#8C6743', sub: '#A68763', note: 'Deep fertile silt-loam · balanced drainage' },
            Black: { top: '#242422', mid: '#383733', sub: '#524E46', note: 'High moisture retention · swells when wet' },
            'Red Sandy': { top: '#9A4726', mid: '#B55B34', sub: '#C97C51', note: 'Fast-draining sandy profile · mulching helps' }
        }[soilKey] || { top: '#6D4C2F', mid: '#8C6743', sub: '#A68763', note: 'Illustrative soil texture profile' };
        const soilLbl = lx.soils[soilKey] || soilKey;
        return `<div class="soil-profile-card">
            <div class="bento-head">
                <div><p class="eyebrow">${esc(lx.sl || 'SOIL HORIZONS')}</p><h4 class="bento-title">${esc(soilLbl)}</h4></div>
                <span class="provenance-pill">${esc(lang === 'te' ? 'సూచనా చిత్రం' : lang === 'hi' ? 'प्रोफ़ाइल चित्रण' : 'Illustrative Profile')}</span>
            </div>
            <svg class="soil-profile-svg" viewBox="0 0 360 88" role="img" aria-label="${esc(soilLbl)}: ${esc(pal.note)}">
                <rect x="0" y="0" width="360" height="22" rx="4" fill="#367B52" opacity="0.88"/>
                <rect x="0" y="22" width="360" height="24" fill="${pal.top}"/>
                <rect x="0" y="46" width="360" height="22" fill="${pal.mid}"/>
                <rect x="0" y="68" width="360" height="20" rx="4" fill="${pal.sub}"/>
                <circle cx="46" cy="34" r="2.2" fill="rgba(255,255,255,0.28)"/><circle cx="132" cy="56" r="3" fill="rgba(255,255,255,0.22)"/><circle cx="245" cy="36" r="2.5" fill="rgba(255,255,255,0.25)"/><circle cx="310" cy="76" r="3.5" fill="rgba(255,255,255,0.20)"/>
                <text x="12" y="15" fill="#F2F5ED" font-size="10.5" font-weight="700">Surface Humus &amp; Organic Matter</text>
                <text x="12" y="38" fill="#F2F5ED" font-size="10.5" font-weight="700">Topsoil (0–25 cm) · Active Root Zone</text>
                <text x="12" y="61" fill="#F2F5ED" font-size="10" font-weight="600">Subsoil Mineral &amp; Moisture Layer</text>
                <text x="12" y="81" fill="#F2F5ED" font-size="9.5" font-weight="600">Parent Bedrock Substrate</text>
            </svg>
            <p class="fine">${esc(pal.note)}</p>
        </div>`;
    };

    const renderDashIntel = () => {
        const mount = $('#dashIntelMount');
        if (!mount) return;
        const s = S.soil;
        const lx = l();
        const doneMsgs = S.voice.msgs.filter(x => !x.loading);
        const lastMsg = doneMsgs.length ? doneMsgs[doneMsgs.length - 1] : null;
        const hasLiveLand = !!s.landData || s.noteKey === 'live';
        const copy = lang === 'te' ? {
            eye: 'రైతు వర్క్‌స్పేస్',
            title: 'ప్రత్యక్ష క్షేత్ర స్థితి & సూచనలు',
            sub: 'మీ ప్రస్తుత ప్లాట్ డేటా మరియు సేవ్ చేసిన సలహాల నిజమైన స్థితి.',
            c1k: 'వాతావరణం & నేల',
            c1Live: s.userAdjusted ? 'సర్దుబాటు చేసింది' : (s.landData?.cached ? 'క్యాష్ డేటా' : 'ప్రత్యక్షం'),
            c1None: 'గుర్తించలేదు',
            c1NoMsg: 'ప్రత్యక్ష వాతావరణం కోసం స్థానాన్ని గుర్తించండి.',
            c1Btn: 'నేల & వాతావరణం తెరవండి',
            c2k: 'వాయిస్ చరిత్ర',
            c2None: 'ఇంకా ప్రశ్నలు లేవు — వాయిస్ లేదా టెక్స్ట్ ద్వారా అడగండి.',
            c2Btn: 'వాయిస్ సహాయకం తెరవండి',
            c3k: 'ఆఫ్‌లైన్ సిద్ధత',
            c3Btn: 'ఆకు స్కాన్ తెరవండి'
        } : lang === 'hi' ? {
            eye: 'किसान कार्यक्षेत्र',
            title: 'वर्तमान खेत स्थिति और सलाह',
            sub: 'केवल वास्तविक सेंसर/API डेटा और सहेजे गए सत्र दिखाता है।',
            c1k: 'मौसम और मिट्टी',
            c1Live: s.userAdjusted ? 'संशोधित' : (s.landData?.cached ? 'कैश डेटा' : 'लाइव'),
            c1None: 'स्थान अज्ञात',
            c1NoMsg: 'लाइव मौसम व मिट्टी के लिए खेत का स्थान चुनें।',
            c1Btn: 'मिट्टी व मौसम खोलें',
            c2k: 'वॉइस इतिहास',
            c2None: 'अभी कोई सहेजा गया प्रश्न नहीं है — वॉइस से पूछें।',
            c2Btn: 'वॉइस सहायक खोलें',
            c3k: 'ऑफ़लाइन तैयारी',
            c3Btn: 'पत्ती स्कैन खोलें'
        } : {
            eye: 'Farmer Workspace',
            title: 'Field Telemetry & Readiness',
            sub: 'Shows only real fetched plot conditions, saved sessions, and offline knowledge status.',
            c1k: 'Plot Weather & Soil',
            c1Live: s.userAdjusted ? 'Adjusted' : (s.landData?.cached ? 'Cached' : 'Live Telemetry'),
            c1None: 'Location Not Detected',
            c1NoMsg: 'Tap Soil & Weather to detect GPS weather and soil pH.',
            c1Btn: 'Open Soil & Weather',
            c2k: 'Saved Advisory Thread',
            c2None: 'No saved Q&A sessions yet — ask via Voice or Quick-Ask.',
            c2Btn: 'Open Voice Companion',
            c3k: 'Offline & AI Readiness',
            c3Btn: 'Open Crop Health'
        };
        const soilLbl = lx.soils?.[s.soil] || s.soil;
        const c1Badge = hasLiveLand ? copy.c1Live : copy.c1None;
        const c1Val = hasLiveLand
            ? `${s.temp}°C · ${s.rain}% · pH ${s.ph.toFixed(1)}`
            : `${soilLbl} (${s.temp}°C · pH ${s.ph.toFixed(1)} preset)`;
        const c1Meta = hasLiveLand ? `${s.coords || 'Plot active'} · ${soilLbl}` : copy.c1NoMsg;
        const chunks = S.health?.chromadb_chunks || S.health?.rag_chunks;
        const c3Val = on
            ? (chunks ? `Online · ${chunks} ICAR chunks ready` : 'Online · Cloud AI + ICAR RAG ready')
            : 'Offline · Verified ICAR cards ready';
        mount.innerHTML = `<div class="section-head"><div><p class="eyebrow">${esc(copy.eye)}</p><h2>${esc(copy.title)}</h2><p class="section-sub">${esc(copy.sub)}</p></div></div>
        <div class="intel-grid">
            <article class="intel-card">
                <div class="intel-card-head"><span class="intel-kicker">${esc(copy.c1k)}</span><span class="intel-status${hasLiveLand ? '' : ' is-warn'}">${esc(c1Badge)}</span></div>
                <div><p class="intel-val">${esc(c1Val)}</p><p class="intel-meta">${esc(c1Meta)}</p></div>
                <button type="button" class="btn btn-outline intel-act" data-nav="soil">${uiIcon('pin')}<span>${esc(copy.c1Btn)}</span></button>
            </article>
            <article class="intel-card">
                <div class="intel-card-head"><span class="intel-kicker">${esc(copy.c2k)}</span><span class="intel-status">${doneMsgs.length} saved</span></div>
                <div><p class="intel-val">${esc(lastMsg ? (lastMsg.q || 'Session active') : 'Ready to listen')}</p><p class="intel-meta">${esc(lastMsg ? (lastMsg.res?.source_used || 'Advised session stored in current thread') : copy.c2None)}</p></div>
                <button type="button" class="btn btn-outline intel-act" data-nav="voice">${uiIcon('mic')}<span>${esc(copy.c2Btn)}</span></button>
            </article>
            <article class="intel-card">
                <div class="intel-card-head"><span class="intel-kicker">${esc(copy.c3k)}</span><span class="intel-status${on ? '' : ' is-warn'}">${esc(on ? 'Connected' : 'Offline Mode')}</span></div>
                <div><p class="intel-val">${esc(c3Val)}</p><p class="intel-meta">Crop disease photo diagnosis compresses to &lt;80 KB JPEG before upload.</p></div>
                <button type="button" class="btn btn-outline intel-act" data-nav="disease">${uiIcon('camera')}<span>${esc(copy.c3Btn)}</span></button>
            </article>
        </div>`;
    };
    const sevC = p => p < 34 ? '#2E9E62' : p < 60 ? '#E0A93B' : '#C4572B';
    const qform = (disabled = false) => `<form class="sb-form cmd-pill" autocomplete="off"><span class="cmd-badge" aria-hidden="true">${uiIcon('sparkle')}</span><input name="q" type="text" placeholder="${esc(u('ty'))}" aria-label="${esc(u('ty'))}"><div class="cmd-actions"><button type="button" class="cmd-mic sb-mic" data-act="mic" aria-pressed="false" aria-label="${esc(u('sp'))}">${uiIcon('mic')}</button><button type="submit" class="cmd-send" aria-label="${esc(u('ask'))}"${disabled ? ' disabled' : ''}>${uiIcon('send')}</button></div></form>`;
    const slider = (k, lab, mn, mx, st, v, ic) => `<label class="sl"><span><span class="sl-label">${ic ? uiIcon(ic) : ''}${lab}</span><span class="sl-val-wrap"><output>${fmt[k](v)}</output><input class="sl-num" type="number" data-k="${k}" min="${mn}" max="${mx}" step="${st}" value="${v}" aria-label="${esc(lab)}"></span></span><input type="range" data-k="${k}" min="${mn}" max="${mx}" step="${st}" value="${v}" style="--sl-p:${Math.round((v - mn) / (mx - mn) * 100)}%"></label>`;
    const opt = (d, v, l2, on2) => `<button class="sb-opt" data-${d}="${v}" aria-pressed="${!!on2}">${l2}</button>`;
    const empty = (e, t) => `<div class="empty"><span>${e}</span><p>${t}</p></div>`;

    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    const voiceRec = {
        state: 'idle',
        active: false,
        rec: null,
        mediaRec: null,
        stream: null,
        audioCtx: null,
        meterRaf: null,
        chunks: [],
        maxTimer: null,
        _cancelled: false,
        btn: null,
        cb: null,
        interim: '',
        toastMsg: '',
        toastTimer: null
    };
    const cleanupMediaStream = () => {
        if (voiceRec.meterRaf) { cancelAnimationFrame(voiceRec.meterRaf); voiceRec.meterRaf = null; }
        if (voiceRec.audioCtx) { try { voiceRec.audioCtx.close(); } catch { } voiceRec.audioCtx = null; }
        const orbBtn = $('#voiceOrbBtn');
        if (orbBtn) orbBtn.style.setProperty('--mic-lvl', '1');
        const mBar = $('#voiceMeterBar');
        if (mBar) mBar.style.width = '12%';
        if (voiceRec.maxTimer) { clearTimeout(voiceRec.maxTimer); voiceRec.maxTimer = null; }
        if (voiceRec.stream) {
            try { voiceRec.stream.getTracks().forEach(t => t.stop()); } catch { }
            voiceRec.stream = null;
        }
        voiceRec.mediaRec = null;
        voiceRec.chunks = [];
    };
    const startVoiceMeter = stream => {
        if (R.classList.contains('calm')) return;
        const AC = window.AudioContext || window.webkitAudioContext;
        if (!AC || !stream) return;
        try {
            const ctx = new AC();
            const src = ctx.createMediaStreamSource(stream);
            const an = ctx.createAnalyser();
            an.fftSize = 64;
            src.connect(an);
            voiceRec.audioCtx = ctx;
            const buf = new Uint8Array(an.frequencyBinCount);
            const loop = () => {
                if (voiceRec.state !== 'recording') return;
                an.getByteTimeDomainData(buf);
                let sum = 0;
                for (let i = 0; i < buf.length; i++) {
                    const d = (buf[i] - 128) / 128;
                    sum += d * d;
                }
                const rms = Math.min(1, Math.sqrt(sum / buf.length) * 3.5);
                const orbBtn = $('#voiceOrbBtn');
                if (orbBtn) orbBtn.style.setProperty('--mic-lvl', (1 + rms * 0.14).toFixed(3));
                const mBar = $('#voiceMeterBar');
                if (mBar) mBar.style.width = `${Math.round(12 + rms * 88)}%`;
                voiceRec.meterRaf = requestAnimationFrame(loop);
            };
            voiceRec.meterRaf = requestAnimationFrame(loop);
        } catch { }
    };
    const syncVoiceUI = () => {
        const strip = $('#voiceLiveStrip');
        const interimEl = $('#voiceInterim');
        const toastEl = $('#voiceToast');
        const isRec = voiceRec.state === 'recording' || (voiceRec.active && !voiceRec.mediaRec);
        const isTrans = voiceRec.state === 'transcribing';
        const hasPendingReply = tab === 'voice' && S.voice.msgs.some(x => x.loading);
        const micSupported = !!SR || (!!(navigator.mediaDevices && navigator.mediaDevices.getUserMedia) && typeof MediaRecorder !== 'undefined');
        const orbState = voiceRec.state === 'denied'
            ? 'denied'
            : voiceRec.state === 'error'
                ? 'error'
                : !micSupported
                    ? 'unavailable'
                    : isRec
                        ? 'listening'
                        : (isTrans || hasPendingReply)
                            ? 'processing'
                            : (spk === 1 && tab === 'voice')
                                ? 'speaking'
                                : 'idle';
        const orbBtn = $('#voiceOrbBtn');
        const orbCap = $('.voice-orb-cap');
        if (orbBtn) orbBtn.dataset.state = orbState;
        if (orbCap) {
            const capMap = {
                idle: u('tapSpeak'),
                listening: u('voiceListening'),
                processing: u('voiceTranscribing'),
                speaking: u('sb2'),
                unavailable: u('voiceUnsupported'),
                denied: u('voicePermDeniedToast'),
                error: u('voiceFail')
            };
            orbCap.textContent = capMap[orbState] || u('tapSpeak');
        }
        const micBtns = $$('.sb-mic, #phMic');
        micBtns.forEach(b => {
            const matches = !voiceRec.btn || b === voiceRec.btn || (tab === 'voice' && b.classList.contains('sb-mic'));
            const act = isRec && matches;
            b.classList.toggle('is-listening', act);
            b.classList.toggle('listening', act);
            b.classList.toggle('is-transcribing', isTrans && matches);
            b.disabled = isTrans;
            b.setAttribute('aria-pressed', String(act));
        });
        if (strip) {
            strip.hidden = !(isRec || isTrans);
            strip.classList.toggle('is-transcribing', isTrans);
            if (interimEl) {
                interimEl.textContent = isTrans
                    ? u('voiceTranscribing')
                    : (voiceRec.interim || (voiceRec.mediaRec ? u('voiceRecPrompt') : u('voiceListening')));
            }
        }
        if (toastEl) {
            toastEl.hidden = !voiceRec.toastMsg;
            toastEl.innerHTML = voiceRec.toastMsg ? `${uiIcon('alert')}<span>${esc(voiceRec.toastMsg)}</span>` : '';
        }
        const phToast = $('#phVoiceToast');
        if (phToast) {
            phToast.hidden = !voiceRec.toastMsg;
            phToast.textContent = voiceRec.toastMsg || '';
        }
    };
    const showVoiceToast = msg => {
        voiceRec.toastMsg = msg || '';
        if (voiceRec.toastTimer) clearTimeout(voiceRec.toastTimer);
        if (msg && view === 'dashboard') {
            let phT = $('#phVoiceToast');
            if (!phT) {
                phT = document.createElement('p');
                phT.id = 'phVoiceToast';
                phT.className = 'ph-voice-toast';
                phT.setAttribute('role', 'status');
                const db = $('#preview .data-bar');
                db?.parentNode?.insertBefore(phT, db);
            }
        }
        syncVoiceUI();
        if (msg) {
            voiceRec.toastTimer = setTimeout(() => {
                voiceRec.toastMsg = '';
                syncVoiceUI();
            }, 5000);
        }
    };
    const stopMic = (cancel = false) => {
        const mr = voiceRec.mediaRec;
        const r = voiceRec.rec;
        if (mr && mr.state === 'recording') {
            voiceRec._cancelled = !!cancel;
            if (cancel) {
                voiceRec.state = 'idle';
                voiceRec.active = false;
                voiceRec.interim = '';
                try { mr.stop(); } catch { cleanupMediaStream(); }
                syncVoiceUI();
            } else {
                try { mr.stop(); } catch { cleanupMediaStream(); voiceRec.state = 'idle'; syncVoiceUI(); }
            }
            return;
        }
        cleanupMediaStream();
        voiceRec.state = 'idle';
        voiceRec.active = false;
        voiceRec.rec = null;
        voiceRec.btn = null;
        voiceRec.cb = null;
        voiceRec.interim = '';
        if (cancel && r) {
            try { r.abort(); } catch { }
        }
        syncVoiceUI();
    };

    const fertCalc = () => {
        const s = S.fert, x = SB.fert.crops[s.crop];
        const b = s.stage === 0 ? [['DAP', x.d], ['MOP', x.m]] : s.stage === 1 ? [['Urea', x.u1]] : [['Urea', x.u2], ['MOP', Math.round(x.m * .8)]];
        const rows = b.map(([n, k]) => {
            const kg = Math.round(k * s.acres * 10) / 10;
            return { n, kg, c: Math.round(kg * PR[n]) };
        });
        const cropTips = l().tips[s.crop];
        const tip = Array.isArray(cropTips) ? (cropTips[s.stage] || cropTips[0]) : cropTips;
        return { rows, total: rows.reduce((a, r) => a + r.c, 0), tip };
    };

    const showOut = () => {
        if (view !== 'dashboard' && innerWidth < 900) {
            $('#sbOut').scrollIntoView({ behavior: R.classList.contains('calm') ? 'auto' : 'smooth', block: 'nearest' });
        }
    };

    const renderIn = () => {
        const el = $('#sbIn'), s = S[tab], lx = l();
        let h = '';
        if (tab === 'voice') {
            h = '';
        } else if (tab === 'disease') {
            const m = s.mode;
            const dropSvg = `<svg class="drop-cam-svg" viewBox="0 0 64 64" width="54" height="54" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22h8l4-6h16l4 6h8a4 4 0 0 1 4 4v22a4 4 0 0 1-4 4H12a4 4 0 0 1-4-4V26a4 4 0 0 1 4-4Z"/><circle cx="32" cy="36" r="9"/><path d="M29 39c2-5 7-7 10-7-1 4-4 8-10 7Z" fill="currentColor" fill-opacity="0.22"/></svg>`;
            const sampleCropLbl = { paddy: lx.crops.Paddy, tomato: lx.crops.Tomato, cotton: lx.crops.Cotton };
            const sampleCards = ['paddy', 'tomato', 'cotton'].map(k =>
                `<button class="sb-opt sample-card" data-smp="${k}" aria-pressed="${s.resKey === k && !s.img}"><img class="sample-thumb" src="assets/icon-leaf.webp" width="38" height="38" alt="${esc(lx.dis[k].n)}" loading="lazy"><span class="sample-meta"><strong>${esc(lx.dis[k].n.split(' (')[0])}</strong><small>${esc(sampleCropLbl[k])}</small></span></button>`
            ).join('');
            h = `<div class="seg2"><button data-dm="photo" aria-pressed="${m === 'photo'}">${uiIcon('camera')} ${u('ph')}</button><button data-dm="text" aria-pressed="${m === 'text'}">${uiIcon('chat')} ${u('ds')}</button></div>` + (m === 'photo'
                ? `<button class="drop" data-act="upload">${dropSvg}<b>${u('up')}</b><small>${u('lite')}</small><div class="drop-tips"><span class="drop-tip">${uiIcon('sun')}<span>${esc(u('tipDay'))}</span></span><span class="drop-tip">${uiIcon('leaf')}<span>${esc(u('tipOne'))}</span></span><span class="drop-tip">${uiIcon('search')}<span>${esc(u('tipClose'))}</span></span></div></button><p class="sb-l">${u('smp')}</p><div class="sample-cards">${sampleCards}</div>`
                : `<p class="sb-l">${u('sym')}</p><div class="opts">${lx.sym.map(([badge, lbl, k]) => opt('sym', k, symBadge(badge) + ' ' + lbl)).join('')}</div>${qform()}`);
        } else if (tab === 'soil') {
            const wPreset = (k, ic, lbl, t2, r2) => `<button class="sb-opt" data-wpre="${k}" aria-pressed="${s.temp === t2 && s.rain === r2}">${uiIcon(ic)} ${lbl}</button>`;
            const noteTxt = s.noteKey === 'live'
                ? `${s.coords} · ${lx.locLive || 'Live Satellite & Weather'}`
                : s.noteKey === 'finding'
                    ? lx.locFinding
                    : s.noteKey === 'offline'
                        ? `${s.coords} · ${lx.locData}`
                        : s.noteKey === 'blocked'
                            ? lx.locBlocked
                            : s.noteKey === 'nosup'
                                ? lx.locNoSup
                                : '';
            h = `<div class="soil-grp"><button class="btn btn-outline wide" data-act="loc">${uiIcon('pin')}${u('dl')}</button>${noteTxt ? `<p class="fine loc-ok" id="locNote">${uiIcon('pin')}<span>${esc(noteTxt)}</span></p>` : `<p class="fine" id="locNote"></p>`}<p class="sb-l">${uiIcon('zap')}${lx.qw}</p><div class="opts">${wPreset('sunny', 'sun', lx.presets.sunny, 30, 10)}${wPreset('cloudy', 'cloud', lx.presets.cloudy, 26, 40)}${wPreset('rainy', 'drop', lx.presets.rainy, 23, 80)}</div></div><div class="soil-grp"><p class="sb-l">${u('sl')}</p><div class="opts">${Object.keys(SOILC).map(k => opt('soil', k, symDot(SOIL_SWATCH[k]) + ' ' + lx.soils[k], k === s.soil)).join('')}</div>${slider('temp', u('tp'), 10, 45, 1, s.temp, 'thermometer')}${slider('rain', u('rn'), 0, 100, 5, s.rain, 'drop')}${slider('ph', u('pH'), 4.5, 9, .1, s.ph, 'flask')}</div><div class="soil-grp"><p class="sb-l">${uiIcon('chat')}${u('or2')}</p>${qform()}</div>`;
        } else if (tab === 'fert') {
            h = `<p class="sb-l">${u('cp')}</p><div class="opts">${['Paddy', 'Wheat', 'Tomato'].map(k => opt('crop', k, uiIcon('leaf') + ' ' + lx.crops[k], k === s.crop)).join('')}</div><p class="sb-l">${u('sg')}</p><div class="opts">${['spark', 'leaf', 'sun'].map((ic, i) => opt('stage', i, `${uiIcon(ic)} ${lx.stages[i]}`, i === s.stage)).join('')}</div>${slider('acres', u('ac'), .5, 10, .5, s.acres, 'leaf')}${slider('budget', u('bg'), 500, 20000, 500, s.budget, 'shield')}<div class="or">${u('or2')}</div>${qform()}`;
        } else if (tab === 'scheme') {
            h = `<p class="sb-l">${u('sc')}</p><div class="sch">${Object.entries(lx.sch).map(([k, d]) => `<button class="sch-card" data-sch="${k}" aria-pressed="${k === s.open}"><span class="e">${SCH_META[k]()}</span><span><b>${d.n}</b><small>${d.k}</small><span class="badges"><i class="bdg">${uiIcon('check')}${u('act')}</i><i class="bdg d">${uiIcon('calendar')}${d.end}</i></span></span></button>`).join('')}</div><div class="or">${u('or2')}</div>${qform()}`;
        } else {
            h = `<p class="sb-l">${u('tpk')}</p><div class="opts">${Object.entries(lx.kn).map(([k, d]) => opt('know', k, uiIcon(k === 'sowing' ? 'leaf' : k === 'pest' ? 'flask' : 'drop') + ' ' + d.t, k === s.topic && !s.ans)).join('')}</div>${qform()}`;
        }
        el.innerHTML = h;
    };

    const renderNpkSegmentsHTML = (rows, lx, fcMap) => {
        const byName = Object.fromEntries(rows.map(r => [r.n, r]));
        const items = ['Urea', 'DAP', 'MOP'].map(n => {
            const kg = byName[n]?.kg || 0;
            const filled = kg <= 0 ? 0 : Math.min(6, Math.max(1, Math.round(Math.sqrt(kg / 260) * 6)));
            const segs = Array.from({ length: 6 }, (_, i) => `<i class="npk-seg${i < filled ? ' is-on' : ''}"></i>`).join('');
            return `<div class="npk-row${kg <= 0 ? ' is-zero' : ''}" data-npk="${n}" data-filled="${filled}"><span class="npk-label"><i class="npk-dot" style="background:${fcMap[n]}"></i>${esc(lx.fn[n])}</span><b class="npk-qty">${kg} ${esc(lx.kgUnit)}</b><div class="npk-segs" aria-hidden="true">${segs}</div></div>`;
        }).join('');
        return `<div class="fert-npk-card"><div class="bento-head"><div><p class="eyebrow">${esc(lx.npkEye)}</p><h4 class="bento-title">${esc(lx.npkTitle)}</h4></div></div><div class="npk-rows">${items}</div></div>`;
    };
    const renderOut = () => {
        const el = $('#sbOut'), s = S[tab], lx = l();
        let h = '';
        sbSpeakText = '';
        if (tab === 'voice') {
            const m = s.msgs;
            const pending = m.some(x => x.loading);
            const chipsList = VOICE_CHIPS[lang] || VOICE_CHIPS.en;
            const chipHtml = chipsList.map(([id, ic, promptTxt]) =>
                `<button type="button" class="voice-chip" data-chip="${esc(promptTxt)}"${pending ? ' disabled' : ''}>${uiIcon(ic)}<span>${esc(promptTxt)}</span></button>`
            ).join('');
            const body = m.length
                ? m.map((x, idx) => {
                    const userBub = `<div class="bub u"><div class="bub-txt">${esc(x.q)}</div>${x.ts ? `<span class="bub-meta">${esc(x.ts)}</span>` : ''}</div>`;
                    if (x.loading) {
                        return userBub + `<div class="bub a is-typing"><div class="bub-head"><svg class="bub-avatar" aria-hidden="true"><use href="#i-logo"></use></svg><strong>AgriVeda</strong><span class="bub-mode${on ? '' : ' off'}">${on ? T[lang].no : T[lang].nf2}</span></div><div class="typing-bub" role="status" aria-label="${esc(loadingText())}"><span class="typing-dots" aria-hidden="true"><i></i><i></i><i></i></span><span>${esc(loadingText())}</span></div><div class="skeleton skeleton-line"></div><div class="skeleton skeleton-bar"></div></div>`;
                    }
                    const isOfflineReply = !on || (x.res?.source_used && /offline|ollama|chromadb/i.test(x.res.source_used));
                    const modeLbl = x.res?.source_used ? x.res.source_used : (x.tag || (on ? T[lang].vo : T[lang].vf));
                    const replyBody = x.err
                        ? renderError(x.err)
                        : x.res
                            ? renderAgriResponseCard(x.res)
                            : `<div class="agri-card"><div class="agri-direct">${esc(x.a || '')}</div></div>`;
                    const actionsBar = !x.err
                        ? `<div class="bub-actions"><button type="button" class="bub-act-btn" data-act="copy-msg" data-msg-idx="${idx}">${uiIcon('copy')}<span>${u('copy')}</span></button><button type="button" class="bub-act-btn" data-act="speak-msg" data-msg-idx="${idx}">${uiIcon('volume')}<span>${u('speakOne')}</span></button></div>`
                        : '';
                    return userBub + `<div class="bub a"><div class="bub-head"><svg class="bub-avatar" aria-hidden="true"><use href="#i-logo"></use></svg><strong>AgriVeda</strong><span class="bub-mode${isOfflineReply ? ' off' : ''}">${esc(modeLbl)}</span>${x.replyTs ? `<span class="bub-time">${esc(x.replyTs)}</span>` : ''}</div>${replyBody}${actionsBar}</div>`;
                }).join('')
                : `<div class="voice-welcome"><img class="voice-hero-icon asset-icon" src="assets/icon-crop.webp" width="76" height="76" alt="AgriVeda crop advisor 3D icon" loading="lazy"><div class="voice-welcome-head"><h4>${esc(u('voiceWelcomeTitle'))}</h4><p>${esc(u('voiceWelcomeSub'))}</p></div><div class="voice-orb-wrap"><button type="button" class="voice-orb sb-mic" id="voiceOrbBtn" data-act="mic" data-state="idle" aria-pressed="false" aria-label="${esc(u('sp'))}"><svg class="voice-orb-petals" viewBox="0 0 120 120" fill="none" stroke="currentColor" stroke-width="1.4" aria-hidden="true"><circle cx="60" cy="60" r="52" stroke-dasharray="6 6"/><path d="M60 8C72 28 72 44 60 60C48 44 48 28 60 8Z" opacity="0.55"/><path d="M112 60C92 72 76 72 60 60C76 48 92 48 112 60Z" opacity="0.55"/><path d="M60 112C48 92 48 76 60 60C72 76 72 92 60 112Z" opacity="0.55"/><path d="M8 60C28 48 44 48 60 60C44 72 28 72 8 60Z" opacity="0.55"/></svg><span class="voice-orb-ring" aria-hidden="true"></span><span class="voice-orb-ring voice-orb-ring--2" aria-hidden="true"></span><span class="voice-orb-wave" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></span>${uiIcon('mic')}</button><small class="voice-orb-cap">${esc(u('tapSpeak'))}</small></div><div class="voice-chips">${chipHtml}</div></div>`;
            const compactStrip = m.length ? `<div class="chips-strip is-compact" aria-label="${esc(u('ex'))}">${chipHtml}</div>` : '';
            const liveStrip = `<div class="voice-live-strip" id="voiceLiveStrip" role="status" aria-live="polite" hidden><span class="eq-bars" aria-hidden="true"><i></i><i></i><i></i><i></i></span><span class="voice-live-txt" id="voiceInterim">${esc(u('voiceListening'))}</span><span class="voice-meter" aria-hidden="true"><i id="voiceMeterBar"></i></span><button type="button" class="voice-stop-btn" id="voiceStopBtn" data-act="stop-mic">${uiIcon('stop')}<span>${esc(u('voiceStop'))}</span></button></div>`;
            const toastHtml = `<div class="voice-toast" id="voiceToast" role="status" hidden></div>`;
            h = `<div class="thread" id="thread">${body}</div>${compactStrip}${liveStrip}${toastHtml}<div class="voice-bar">${qform(pending)}</div>`;
            const lastDone = [...m].reverse().find(x => x.res || x.a);
            sbText = lastDone ? (lastDone.res ? agriToSpeechText(lastDone.res) : lastDone.a) : '';
            sbSpeakText = lastDone ? (lastDone.res?.direct_answer || sbText) : '';
        } else if (tab === 'disease') {
            const leafFrameHtml = s.img
                ? `<div class="scan-frame${s.loading ? ' is-scanning' : ''}"><img class="res-img" src="${s.img}" alt="Leaf">${s.loading ? '<div class="scan-laser" aria-hidden="true"></div>' : ''}<div class="scan-actions"><span class="provenance-pill">${uiIcon('camera')}<span>${esc(lx.photoTag || 'Photo Upload')}</span></span><div class="scan-btn-row"><button type="button" class="btn btn-outline scan-act-btn" data-act="upload">${uiIcon('camera')}<span>${esc(lang === 'te' ? 'ఫోటో మార్చండి' : lang === 'hi' ? 'फोटो बदलें' : 'Replace Photo')}</span></button><button type="button" class="btn btn-ghost scan-act-btn" data-act="clear-leaf">${esc(lang === 'te' ? 'తొలగించు' : lang === 'hi' ? 'हटाएं' : 'Remove')}</button></div></div></div>`
                : '';
            if (s.loading) {
                const disSkel = `<div class="skeleton-card" role="status" aria-label="${esc(loadingText())}"><div style="display:flex;gap:14px;align-items:center"><div class="skeleton skeleton-circle"></div><div style="flex:1;display:grid;gap:8px"><div class="skeleton skeleton-line"></div><div class="skeleton skeleton-bar"></div></div></div><div class="skeleton skeleton-line"></div><div class="skeleton skeleton-bar"></div></div>`;
                h = `<div class="res">${leafFrameHtml}${s.info ? `<p class="fine info">${esc(s.info)}</p>` : ''}${renderLoading()}${disSkel}</div>`;
                sbText = '';
            } else if (s.error || s.apiRes) {
                h = `<div class="res">${leafFrameHtml}${s.info ? `<p class="fine info">${esc(s.info)}</p>` : ''}${s.error ? renderError(s.error) : renderAgriResponseCard(s.apiRes)}<p class="confidence-note">${esc(lx.disFoot || 'AI diagnosis is advisory — verify field symptoms before applying chemical sprays.')}</p></div>`;
                sbText = s.apiRes ? agriToSpeechText(s.apiRes) : '';
            } else {
                const k = s.resKey;
                if (!k) {
                    h = empty(uiIcon('search'), lx.disEmpty);
                    sbText = '';
                } else {
                    const d = lx.dis[k], sev = DIS_SEV[k], conf = DIS_CONF[k];
                    const sevCol = '#E5B96B';
                    const confCol = R.dataset.theme === 'sun' ? '#12372A' : '#D8EF65';
                    const provBadge = s.img ? lx.photoTag : s.sample ? lx.sampleTag : lx.descTag;
                    h = `<div class="res">${leafFrameHtml}<div class="res-top"><span class="big-e">${escDisIcon[k]()}</span><div><span class="sb-tag">${esc(provBadge)}</span><h4>${esc(d.n)}</h4></div></div><div class="dis-gauges-card"><div class="gauges"><div class="g">${ring(sev, sevCol)}<small>${u('sv')}</small></div><div class="g">${ring(conf, confCol)}<small>${u('cf')}</small></div>${s.info ? `<p class="fine info">${esc(s.info)}</p>` : ''}</div><p class="confidence-note">${esc(lang === 'te' ? 'విశ్వాస స్కోర్ సూచన మాత్రమే — పిచికారీ ముందు పొలంలో లక్షణాలు సరిచూసుకోండి.' : lang === 'hi' ? 'विश्वास स्कोर केवल मार्गदर्शन है — छिड़काव से पहले खेत में लक्षण अवश्य जांचें।' : 'Confidence & demo values are advisory only — verify leaf symptoms before spraying.')}</p></div><div class="dis-what-card"><p class="what"><b>${u('wh')}</b>${d.what}</p></div><h5>${u('td')}</h5><ol class="steps">${d.steps.map(([, txt], i) => `<li><span class="step-num">${i + 1}</span><span>${txt}</span></li>`).join('')}</ol><p class="fine">${lx.disFoot}</p></div>`;
                    sbText = `${d.n}. ${d.what} ${d.steps.map(x => x[1]).join('. ')}`;
                }
            }
        } else if (tab === 'soil') {
            const t = s.temp, r = s.rain, p = s.ph;
            const v = r >= 60 ? ['stop', uiIcon('alert'), lx.verdicts.stop] : t >= 34 ? ['warn', uiIcon('thermometer'), lx.verdicts.hot] : r >= 30 ? ['warn', uiIcon('cloud'), lx.verdicts.mild] : ['ok', uiIcon('check'), lx.verdicts.ok];
            const tl = lx.tempLbl[t < 22 ? 0 : t >= 34 ? 2 : 1];
            const rl = lx.rainLbl[r >= 60 ? 2 : r >= 30 ? 1 : 0];
            const ps = lx.phLbl[p < 5.5 ? 0 : p > 7.8 ? 2 : 1];
            const rt = r >= 60 ? lx.rainTimes.high : r >= 30 ? lx.rainTimes.mid : lx.rainTimes.low;
            const ft = r >= 60 ? lx.fertTimes.high : t >= 34 ? lx.fertTimes.hot : lx.fertTimes.ok;
            const cr = Array.isArray(s.topCrops) && s.topCrops.length
                ? s.topCrops.map(x => `${lx.crops[x.crop] || x.crop} (${x.confidence_pct}%)`)
                : SOILC[s.soil].map(c => lx.crops[c]);
            const tm = T[lang];
            const soilProv = s.userAdjusted
                ? `<span class="provenance-pill is-adjusted">${uiIcon('zap')}<span>${esc(lang === 'te' ? 'వినియోగదారు సర్దుబాటు చేసిన పరిస్థితులు' : lang === 'hi' ? 'उपयोगकर्ता द्वारा संशोधित स्थितियां' : 'User-Adjusted Conditions')}</span></span>`
                : s.landData?.cached
                    ? `<span class="provenance-pill">${uiIcon('pin')}<span>${esc(`Cached Plot Weather · ${s.coords || ''}`)}</span></span>`
                    : s.noteKey === 'live'
                        ? `<span class="provenance-pill">${uiIcon('pin')}<span>${esc(`Live Weather (Open-Meteo)${s.coords ? ' · ' + s.coords : ''}`)}</span></span>`
                        : `<span class="provenance-pill">${uiIcon('cloud')}<span>${esc(lang === 'te' ? 'ప్రీసెట్ / ఆఫ్‌లైన్ డిఫాల్ట్స్' : lang === 'hi' ? 'प्रीसेट / ऑफ़लाइन डिफ़ॉल्ट' : 'Preset / Offline Defaults')}</span></span>`;
            const soilProfileCard = buildSoilCrossSectionSVG(s.soil, lx);
            const cropPanel = `<div class="soil-ml-panel"><div class="bento-head"><div><p class="eyebrow">${esc(u('cr'))}</p><h4 class="bento-title">${esc(tm.bento_ml_title || 'Top Crop Suitability')}</h4></div></div>${buildRankedCropBarsHTML(s, lx)}</div>`;
            const sparkPanel = `<div class="soil-spark-panel"><div class="bento-head"><div><p class="eyebrow">${esc(tm.bento_rain_eye || 'MOISTURE & RAIN')}</p><h4 class="bento-title">${esc(tm.bento_rain_title || 'Spray Window')}</h4></div><div class="spark-seg" role="group"><button type="button" class="spark-tab${s.sparkRange === 'today' ? ' on' : ''}" data-spark-range="today" aria-pressed="${s.sparkRange === 'today'}">${esc(tm.spark_today || 'Today')}</button><button type="button" class="spark-tab${s.sparkRange === '3day' ? ' on' : ''}" data-spark-range="3day" aria-pressed="${s.sparkRange === '3day'}">${esc(tm.spark_3day || '3-Day')}</button></div></div>${buildRainSparklineHTML(s, lx)}</div>`;
            const extraAns = s.loading ? `<div class="ans">${renderLoading()}</div>` : s.error ? `<div class="ans">${renderError(s.error)}</div>` : s.apiRes ? `<div class="ans">${renderAgriResponseCard(s.apiRes)}</div>` : s.ans ? `<div class="ans">${uiIcon('chat')} ${esc(s.ans)}</div>` : '';
            h = `<div class="data-provenance-row">${soilProv}</div><div class="verdict ${v[0]}"><span>${v[1]}</span><div>${v[2]}</div></div><div class="tiles"><div class="tile"><div class="thermo"><i style="height:${Math.round((t - 10) / 35 * 100)}%"></i></div><b>${t}°C</b><small>${tl}</small></div><div class="tile">${ring(r, r >= 60 ? '#3B7FB5' : '#6FA8D6', 1)}<small>${rl}</small></div><div class="tile"><div class="ph"><i style="left:${Math.round((p - 4.5) / 4.5 * 100)}%"></i></div><b>pH ${p.toFixed(1)}</b><small>${ps}</small></div></div>${soilProfileCard}${cropPanel}${sparkPanel}<div class="sug"><div><em>${assetIcon('icon-weather.webp', 'drop')}</em><span><small>${u('rt')}</small><p>${rt}</p></span></div><div><em>${assetIcon('icon-soil.webp', 'flask')}</em><span><small>${u('ft')}</small><p>${ft}</p></span></div></div>${extraAns}`;
            sbText = s.apiRes ? agriToSpeechText(s.apiRes) : `${v[2]} ${rt} ${u('cr')}: ${cr.join(', ')}. ${u('ft')}: ${ft}`;
        } else if (tab === 'fert') {
            const c = fertCalc(), s2 = S.fert, over = c.total > s2.budget, pc = Math.min(100, Math.round(c.total / s2.budget * 100));
            const fcMap = R.dataset.theme === 'sun'
                ? { Urea: '#12372A', DAP: '#C89B52', MOP: '#8C5E3C' }
                : { Urea: '#77D99A', DAP: '#E5B96B', MOP: '#D8EF65' };
            let a = 0;
            const g = c.rows.map(r => {
                const q = c.total ? r.c / c.total * 100 : 0;
                const x = `${fcMap[r.n]} ${a}% ${a + q}%`;
                a += q;
                return x;
            }).join(',');
            const cropLbl = lx.crops[s2.crop], stageLbl = lx.stages[s2.stage];
            const firstItem = lx.fnShort[c.rows[0].n];
            const budMsgText = over
                ? lx.overBud((c.total - s2.budget).toLocaleString('en-IN'), firstItem)
                : `${u('ok')}: ₹${(s2.budget - c.total).toLocaleString('en-IN')} ${lx.left}`;
            const sumLine = c.rows.map(r => `${lx.fnShort[r.n]} ${r.kg} ${lx.kgUnit}`).join(' + ');
            const extraAns = s2.loading ? `<div class="ans">${renderLoading()}</div>` : s2.error ? `<div class="ans">${renderError(s2.error)}</div>` : s2.apiRes ? `<div class="ans">${renderAgriResponseCard(s2.apiRes)}</div>` : s2.ans ? `<div class="ans">${uiIcon('chat')} ${esc(s2.ans)}</div>` : '';
            const npkCard = renderNpkSegmentsHTML(c.rows, lx, fcMap);
            h = `<div class="fert-cost-card"><div class="fert-top"><div class="donut" style="background:conic-gradient(${g})"><b>₹${c.total.toLocaleString('en-IN')}</b><small>${u('cs')}</small></div><ul class="legend">${c.rows.map(r => `<li><i style="background:${fcMap[r.n]}"></i><span>${lx.fn[r.n]}</span><b>${r.kg} ${lx.kgUnit}</b></li>`).join('')}</ul></div><div class="bud-w"><div class="bud${over ? ' over' : ''}"><i style="width:${pc}%"></i></div><p class="${over ? 'warn-t' : 'ok-t'}">${uiIcon(over ? 'alert' : 'check')}<span>${esc(budMsgText)}</span></p></div></div>${npkCard}<div class="sug"><div><em>${assetIcon('icon-fertilizer.webp', 'flask')}</em><span><small>${cropLbl} · ${stageLbl} · ${s2.acres} ${lx.acUnit}</small><p>${sumLine}</p></span></div><div><em>${uiIcon('spark')}</em><span><small>${lx.tipLabel}</small><p>${c.tip}</p></span></div></div>${extraAns}<p class="fine">${lx.priceNote}</p>`;
            sbText = s2.apiRes ? agriToSpeechText(s2.apiRes) : `${cropLbl}, ${stageLbl}. ${sumLine}. ${u('cs')} ₹${c.total}. ${budMsgText}`;
        } else if (tab === 'scheme') {
            const d = lx.sch[s.open];
            const extraAns = s.loading ? `<div class="ans">${renderLoading()}</div>` : s.error ? `<div class="ans">${renderError(s.error)}</div>` : s.apiRes ? `<div class="ans">${renderAgriResponseCard(s.apiRes)}</div>` : s.ans ? `<div class="ans">${uiIcon('chat')} ${esc(s.ans)}</div>` : '';
            h = `${extraAns}<div class="scheme-disclosure">${uiIcon('shield')}<span>${esc(lang === 'te' ? 'సూచనా పథకం సారాంశం — దరఖాస్తు ముందు అధికారిక పోర్టల్‌లో తాజా తేదీలు & నిబంధనలు సరిచూడండి.' : lang === 'hi' ? 'स्थिर योजना सारांश — आवेदन से पहले आधिकारिक पोर्टल पर सक्रिय तिथियां व पात्रता जांचें।' : 'Static scheme reference — verify active enrollment dates & eligibility on official government portals before applying.')}</span></div><div class="res-top"><span class="big-e">${SCH_META[s.open]()}</span><div><span class="sb-tag">${uiIcon('check')} ${u('act')}</span><h4>${d.n}</h4></div></div><div class="benefit"><small>${u('bn')}</small><b>${d.k}</b><p>${d.sub}</p></div><div class="deadline"><span>${uiIcon('calendar')}</span><div><small>${u('end')}</small><b>${d.end}</b><p>${d.endNote}</p></div></div><h5>${u('el')}</h5><ul class="chk">${d.elig.map(x => `<li>${uiIcon('check')}<span>${x}</span></li>`).join('')}</ul><h5>${u('dc')}</h5><div class="opts">${d.docs.map(x => `<span class="sb-pill">${uiIcon('doc')}<span>${x}</span></span>`).join('')}</div><h5>${u('ap')}</h5><p class="what">${d.apply}</p>`;
            sbText = s.apiRes ? agriToSpeechText(s.apiRes) : `${d.n}. ${d.k}. ${d.sub}. ${d.end}. ${d.endNote}. ${u('el')}: ${d.elig.join(', ')}.`;
        } else {
            if (s.loading || s.error || s.apiRes) {
                h = `<div class="res-top"><span class="big-e">${uiIcon('book')}</span><div><h4>${esc(s.ans?.t || u('tpk'))}</h4></div></div>${s.loading ? renderLoading() : s.error ? renderError(s.error) : renderAgriResponseCard(s.apiRes)}`;
                sbText = s.apiRes ? agriToSpeechText(s.apiRes) : '';
            } else {
                const k = lx.kn[s.topic], d = s.ans || { t: k.t, g: lx.knTag, d: k.d, m: k.m };
                h = `<div class="know-badges-row"><span class="provenance-pill">${uiIcon('book')}<span>${esc(lang === 'te' ? 'ఆఫ్‌లైన్ హ్యాండ్‌బుక్' : lang === 'hi' ? 'ऑफ़लाइन पुस्तिका' : 'Offline Reference Guide')}</span></span></div><div class="res-top"><span class="big-e">${s.ans ? uiIcon('book') : KN_ICON[s.topic]()}</span><div><span class="sb-tag">${esc(d.g || lx.knTag)}</span><h4>${esc(d.t)}</h4></div></div><p class="what">${esc(d.d)}</p>${d.m ? `<ul class="sb-metrics">${d.m.map(x => `<li>${esc(x)}</li>`).join('')}</ul>` : ''}<details class="know-note-details"><summary><span>${esc(lang === 'te' ? 'పొలం ఆచరణ గమనిక' : lang === 'hi' ? 'खेत प्रबंधन नोट' : 'Field Best-Practice Note')}</span><span>+</span></summary><p>${esc(lang === 'te' ? 'సూర్యోదయం తర్వాత లేదా సాయంత్రం చల్లటి వేళల్లో పంట పరిశీలన & పిచికారీ చేస్తే మెరుగైన ఫలితం ఉంటుంది.' : lang === 'hi' ? 'सुबह या देर शाम कम तापमान में फसल निरीक्षण और छिड़काव करना अधिक प्रभावी रहता है।' : 'Inspect foliage early morning or late afternoon and check wind speed before any field application.')}</p></details>`;
                sbText = `${d.t}. ${d.d}`;
            }
        }
        const fertPrevShown = tab === 'fert' ? $('#sbOut .donut b')?.textContent : null;
        el.innerHTML = h;
        if (tab === 'fert') {
            const c2 = fertCalc(), costEl = $('#sbOut .donut b');
            if (costEl) {
                const parsedPrev = fertPrevShown ? Number(fertPrevShown.replace(/[^\d]/g, '')) : NaN;
                const prevStored = typeof S.fert.prevTotal === 'number' ? S.fert.prevTotal : null;
                S.fert.prevTotal = c2.total;
                if (prevStored !== null && prevStored !== c2.total) {
                    const fromVal = Number.isFinite(parsedPrev) ? parsedPrev : prevStored;
                    countUp(costEl, c2.total, {
                        from: fromVal,
                        duration: 360,
                        format: v => '₹' + Math.round(v).toLocaleString('en-IN')
                    });
                } else {
                    costEl.textContent = '₹' + Math.round(c2.total).toLocaleString('en-IN');
                }
            }
        }
        if (tab === 'soil') {
            const nextPcts = {};
            $$('#sbOut .crop-rank-row').forEach(row => {
                const key = row.dataset.cropKey || '';
                const pctEl = row.querySelector('.crop-rank-pct');
                const fillEl = row.querySelector('.crop-rank-fill');
                const tgt = Number(pctEl?.dataset.targetPct || 0);
                const prev = Number(pctEl?.dataset.prevPct || 0);
                nextPcts[key] = tgt;
                if (pctEl) countUp(pctEl, tgt, { from: prev, suffix: '%', duration: 420 });
                if (fillEl) requestAnimationFrame(() => { if (fillEl.isConnected) fillEl.style.width = `${tgt}%`; });
            });
            S.soil.prevCropPcts = nextPcts;
        }
        if (!sbSpeakText) sbSpeakText = S[tab]?.apiRes?.direct_answer || sbText;
        syncVoiceUI();
        requestAnimationFrame(() => {
            const th = $('#thread');
            if (th) th.scrollTop = th.scrollHeight;
        });
        const lb = $('#sbListen');
        if (lb) {
            lb.disabled = !sbText;
            if (!sbText) lb.setAttribute('title', u('listenEmptyTip'));
            else lb.removeAttribute('title');
        }
    };

    let lastViewActive = null;
    const animateAboutStats = () => {
        const els = $$('#view-about .specs li b');
        if (els.length < 4) return;
        countUp(els[0], 80, { prefix: '< ', suffix: ' KB', duration: 480 });
        const kbCount = Number(S.health?.chroma_docs || S.health?.chroma_documents) || 54;
        const kbSuffix = lang === 'te' ? ' ICAR పత్రాలు' : lang === 'hi' ? ' ICAR दस्तावेज़' : ' ICAR Docs';
        countUp(els[1], kbCount, { suffix: kbSuffix, duration: 480 });
        countUp(els[2], 3, { suffix: '+', duration: 480 });
        const s4Txt = T[lang].s4b || '100% Free';
        countUp(els[3], 100, { suffix: s4Txt.replace(/^100/, ''), duration: 480 });
    };
    const renderView = () => {
        const isDash = view === 'dashboard', isAbout = view === 'about', isTool = view === 'tool';
        const enteringAbout = isAbout && lastViewActive !== 'about';
        lastViewActive = isDash ? 'dashboard' : isAbout ? 'about' : tab;
        document.body.classList.toggle('is-landing-view', isDash);
        appShell?.classList.toggle('is-landing-view', isDash);
        const dashEl = $('#view-dashboard'), aboutEl = $('#view-about'), toolEl = $('#view-tool');

        dashEl.hidden = !isDash;
        dashEl.classList.toggle('active', isDash);
        aboutEl.hidden = !isAbout;
        aboutEl.classList.toggle('active', isAbout);
        toolEl.hidden = !isTool;
        toolEl.classList.toggle('active', isTool);

        const activeKey = isDash ? 'dashboard' : isAbout ? 'about' : tab;
        const t = T[lang];
        const navLabels = {
            dashboard: t.nd, voice: t.bv, disease: t.bl, soil: t.bs,
            fert: t.bf2, scheme: t.bsc, know: t.bk, about: t.na
        };
        const topSec = $('#topbarSection');
        if (topSec) topSec.textContent = navLabels[activeKey] || t.nd;

        const syncBtn = (b, act) => {
            b.classList.toggle('on', act);
            b.classList.toggle('is-active', act);
            if (act) b.setAttribute('aria-current', 'page');
            else b.removeAttribute('aria-current');
        };
        $$('.ln-link').forEach(b => syncBtn(b, b.dataset.nav === activeKey));
        $$('.side-opt').forEach(b => syncBtn(b, b.dataset.nav === activeKey));
        $$('.dock [data-dock]').forEach(b => syncBtn(b, b.dataset.dock === activeKey));
        $$('.more-item').forEach(b => syncBtn(b, b.dataset.nav === activeKey));
        if (moreBtn) {
            const inMore = ['fert', 'scheme', 'know', 'about'].includes(activeKey);
            moreBtn.classList.toggle('on', inMore);
            moreBtn.classList.toggle('is-active', inMore);
        }

        if (isTool) {
            $('#sandbox').classList.toggle('voice-mode', tab === 'voice');
            const meta = (T[lang].views && T[lang].views[tab]) || T.en.views[tab];
            $('#toolEyebrow').textContent = meta.e;
            $('#toolTitle').textContent = meta.t;
            $('#toolDesc').textContent = meta.d;
            renderIn();
            renderOut();
            if (tab === 'soil' && !S.soil.topCrops && !S.soil.mlLoading) refreshMlCrops(0);
            const vc = $('#voiceClear');
            if (vc) vc.hidden = !(tab === 'voice' && S.voice.msgs.length > 0);
        } else {
            $('#sandbox').classList.remove('voice-mode');
        }
        if (enteringAbout) animateAboutStats();
        if (view === 'dashboard') renderDashIntel();
        syncAboutKbStat();
    };

    const navigate = (target, val, pushHash = true) => {
        stopMic(true);
        setMoreOpen(false);
        if (target === 'dashboard' || target === 'about') {
            view = target;
        } else {
            view = 'tool';
            tab = target;
            if (val) {
                if (target === 'scheme') { S.scheme.open = val; S.scheme.ans = null; }
                if (target === 'know') { S.know.topic = val; S.know.ans = null; }
            }
        }
        if (pushHash) {
            const nextHash = VIEW_HASH[view === 'tool' ? tab : view] || '#dashboard';
            if (location.hash !== nextHash) history.pushState(null, '', nextHash);
        }
        renderView();
        scrollTo({ top: 0, behavior: R.classList.contains('calm') ? 'auto' : 'smooth' });
    };

    const applyHash = () => {
        stopMic(true);
        setMoreOpen(false);
        const raw = location.hash.replace(/^#/, '').toLowerCase();
        const mapped = HASH_MAP[raw];
        if (!mapped || mapped === 'dashboard' || mapped === 'about') view = mapped || 'dashboard';
        else { view = 'tool'; tab = mapped; }
        renderView();
    };

    const both = () => { renderIn(); renderOut(); showOut(); };

    const submitQ = async (v, opts = {}) => {
        const s = S[tab];
        const reqId = ++apiReqSeq;
        const fromVoice = !!opts?.fromVoice;
        stopAudioPlayback(false);
        if (tab === 'voice') {
            if (s.msgs.some(x => x.loading)) return;
            const nowTs = () => new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
            const entry = { q: v, ts: nowTs(), replyTs: '', loading: true, res: null, err: null };
            s.msgs.push(entry);
            renderOut();
            const vc = $('#voiceClear');
            if (vc) vc.hidden = false;
            $('#sbOut input[name=q]')?.focus({ preventScroll: true });
            try {
                const res = await apiChat(v);
                entry.loading = false;
                entry.res = res;
                entry.replyTs = nowTs();
            } catch (err) {
                entry.loading = false;
                entry.replyTs = nowTs();
                if (!on) {
                    const r = match(v);
                    entry.a = r.a;
                    entry.tag = r.tag;
                } else {
                    entry.err = err?.message || 'Unable to reach AgriVeda backend';
                }
            }
            if (tab === 'voice') {
                renderOut();
                if (fromVoice && !entry.err) {
                    const spoken = entry.res?.direct_answer || entry.a || '';
                    if (spoken) say(spoken, { auto: true });
                }
            }
            return;
        }
        if (tab === 'disease') {
            s.sample = 0;
            s.img = null;
            s.mode = 'text';
            s.info = v;
        } else if (tab === 'fert') {
            const q = v.toLowerCase();
            if (/wheat|గోధుమ|गेहूं/.test(q)) s.crop = 'Wheat';
            else if (/tomato|టమాట|टमाटर/.test(q)) s.crop = 'Tomato';
            else if (/paddy|rice|వరి|धान/.test(q)) s.crop = 'Paddy';
            const m = q.match(/(\d+)\s*(day|days|రోజు|दिन)/);
            if (m) s.stage = +m[1] <= 20 ? 0 : +m[1] <= 45 ? 1 : 2;
        } else if (tab === 'scheme') {
            const m = smatch(v);
            s.open = m.k;
        } else if (tab === 'know') {
            s.ans = { g: 'AgriVeda', t: v, d: '' };
        }
        s.loading = true;
        s.error = null;
        s.apiRes = null;
        if (tab === 'soil') renderOut();
        else both();
        showOut();
        try {
            const res = await apiChat(v);
            if (reqId !== apiReqSeq && S[tab] !== s) return;
            s.loading = false;
            s.apiRes = res;
        } catch (err) {
            if (!on) {
                const r = match(v);
                s.loading = false;
                if (tab === 'know') s.ans = { g: r.tag, t: v, d: r.a };
                else s.ans = r.a;
            } else {
                s.loading = false;
                s.error = err?.message || 'Unable to reach AgriVeda backend';
            }
        }
        renderOut();
        showOut();
    };

    const sbIn = $('#sbIn'), sandboxEl = $('#sandbox');
    sandboxEl.addEventListener('click', e => {
        const b = e.target.closest('button');
        if (!b) return;
        const d = b.dataset, s = S[tab], lx = l();
        if (d.act === 'upload') $('#leafFile').click();
        else if (d.act === 'mic') runMic(b, submitQ);
        else if (d.act === 'stop-mic') stopMic(true);
        else if (d.act === 'copy-msg') {
            const idx = Number(d.msgIdx);
            const entry = S.voice.msgs[idx];
            const txt = entry ? (entry.res ? agriToSpeechText(entry.res) : (entry.a || '')) : '';
            if (!txt) return;
            const markCopied = () => {
                b.classList.add('is-copied');
                b.innerHTML = `${uiIcon('check')}<span>${esc(u('copied'))}</span>`;
                setTimeout(() => {
                    if (!b.isConnected) return;
                    b.classList.remove('is-copied');
                    b.innerHTML = `${uiIcon('copy')}<span>${esc(u('copy'))}</span>`;
                }, 1600);
            };
            if (navigator.clipboard?.writeText) {
                navigator.clipboard.writeText(txt).then(markCopied).catch(() => {
                    try {
                        const ta = document.createElement('textarea');
                        ta.value = txt; ta.style.position = 'fixed'; ta.style.opacity = '0';
                        document.body.appendChild(ta); ta.select(); document.execCommand('copy');
                        ta.remove(); markCopied();
                    } catch { }
                });
            } else {
                try {
                    const ta = document.createElement('textarea');
                    ta.value = txt; ta.style.position = 'fixed'; ta.style.opacity = '0';
                    document.body.appendChild(ta); ta.select(); document.execCommand('copy');
                    ta.remove(); markCopied();
                } catch { }
            }
        }
        else if (d.act === 'speak-msg') {
            const idx = Number(d.msgIdx);
            const entry = S.voice.msgs[idx];
            const txt = entry ? (entry.res ? (entry.res.direct_answer || agriToSpeechText(entry.res)) : (entry.a || '')) : '';
            if (txt) say(txt);
        }
        else if (d.chip) {
            if (S.voice.msgs.some(x => x.loading)) return;
            const inp = $('#sbOut input[name=q]');
            if (inp) inp.value = d.chip;
            submitQ(d.chip);
        }
        else if (d.act === 'loc') {
            const n = $('#locNote');
            if (!navigator.geolocation) {
                S.soil.noteKey = 'nosup';
                n.textContent = lx.locNoSup;
                return;
            }
            n.textContent = lx.locFinding;
            navigator.geolocation.getCurrentPosition(async p => {
                const lat = Number(p.coords.latitude.toFixed(4));
                const lon = Number(p.coords.longitude.toFixed(4));
                Object.assign(S.soil, {
                    lat, lon, noteKey: 'finding', loading: true, error: null, ans: null,
                    coords: `${lat.toFixed(2)}°, ${lon.toFixed(2)}°`
                });
                both();
                try {
                    const land = await apiLand(lat, lon);
                    const w = land?.weather || null;
                    const sg = land?.soilgrids || null;
                    if (w && typeof w.temperature_2m === 'number') S.soil.temp = Math.min(45, Math.max(10, Math.round(w.temperature_2m)));
                    if (w && typeof w.relative_humidity_2m === 'number') S.soil.humidity = Math.round(w.relative_humidity_2m);
                    if (w && typeof w.wind_speed_10m === 'number') S.soil.wind = w.wind_speed_10m;
                    if (w && typeof w.precipitation === 'number') S.soil.precipMm = w.precipitation;
                    if (w && typeof w.precipitation_probability === 'number') {
                        S.soil.rain = Math.min(100, Math.max(0, Math.round(w.precipitation_probability)));
                    } else if (w && typeof w.precipitation === 'number') {
                        S.soil.rain = Math.min(100, Math.max(0, Math.round(w.precipitation * 15)));
                    }
                    if (sg && typeof sg.phh2o === 'number') S.soil.ph = Math.min(9, Math.max(4.5, Number(sg.phh2o.toFixed(1))));
                    if (Array.isArray(land?.top_crops) && land.top_crops.length) S.soil.topCrops = land.top_crops;
                    S.soil.noteKey = w ? 'live' : 'offline';
                    S.soil.userAdjusted = false;
                    S.soil.landData = land;
                    S.soil.apiRes = buildLandAgriResponse(land, l());
                    S.soil.loading = false;
                } catch (err) {
                    S.soil.noteKey = 'offline';
                    S.soil.loading = false;
                    S.soil.error = err?.message || 'Unable to fetch live weather/soil telemetry';
                }
                both();
            }, () => {
                S.soil.noteKey = 'blocked';
                renderIn();
            }, { timeout: 8000 });
        }
        else if (d.act === 'clear-leaf') {
            S.disease.img = null; S.disease.info = ''; S.disease.loading = false; S.disease.error = null; S.disease.apiRes = null; S.disease.sample = 0; S.disease.resKey = S.disease.mode === 'photo' ? 'paddy' : null; both();
        }
        else if (d.dm) { s.mode = d.dm; renderIn(); }
        else if (d.smp) { s.resKey = d.smp; s.sample = 1; s.img = null; s.loading = false; s.error = null; s.apiRes = null; both(); }
        else if (d.sym) { const i = sbIn.querySelector('input[name=q]'); i.value = d.sym; sbIn.querySelector('form').requestSubmit(); }
        else if (d.wpre) {
            const P = { sunny: [30, 10], cloudy: [26, 40], rainy: [23, 80] }[d.wpre];
            if (P) { S.soil.temp = P[0]; S.soil.rain = P[1]; S.soil.userAdjusted = true; S.soil.ans = null; S.soil.apiRes = null; S.soil.error = null; renderIn(); renderOut(); refreshMlCrops(0); }
        }
        else if (d.soil) { s.soil = d.soil; s.userAdjusted = true; s.ans = null; s.apiRes = null; s.error = null; renderIn(); renderOut(); if (tab === 'soil') refreshMlCrops(0); }
        else if (d.crop) { s.crop = d.crop; s.ans = null; s.apiRes = null; s.error = null; renderIn(); renderOut(); }
        else if (d.stage !== undefined) { s.stage = +d.stage; s.ans = null; s.apiRes = null; s.error = null; renderIn(); renderOut(); }
        else if (d.sch) { s.open = d.sch; s.ans = null; s.apiRes = null; s.error = null; both(); }
        else if (d.know) { s.topic = d.know; s.ans = null; s.apiRes = null; s.error = null; both(); }
        else if (d.ex) submitQ(T[lang].pk[d.ex].q);
    });

    sandboxEl.addEventListener('submit', e => {
        const f = e.target;
        if (!f.matches('.sb-form')) return;
        e.preventDefault();
        const v = f.q.value.trim();
        if (!v) return;
        f.reset();
        submitQ(v);
    });

    sbIn.addEventListener('input', e => {
        const r = e.target;
        if (r.type !== 'range' && !r.classList.contains('sl-num')) return;
        const k = r.dataset.k, s = S[tab];
        const slLabel = r.closest('.sl');
        const rangeEl = r.type === 'range' ? r : slLabel?.querySelector('input[type="range"]');
        const numEl = r.classList.contains('sl-num') ? r : slLabel?.querySelector('.sl-num');
        const mn = +(rangeEl?.min ?? r.min ?? 0), mx = +(rangeEl?.max ?? r.max ?? 100);
        let v = parseFloat(r.value);
        if (!Number.isFinite(v)) return;
        v = Math.min(mx, Math.max(mn, v));
        s[k] = v;
        if (tab === 'soil') s.userAdjusted = true;
        s.ans = null;
        if (rangeEl) {
            if (r !== rangeEl) rangeEl.value = v;
            rangeEl.style.setProperty('--sl-p', `${mx > mn ? Math.round((v - mn) / (mx - mn) * 100) : 0}%`);
        }
        if (numEl && r !== numEl) numEl.value = v;
        const outEl = slLabel?.querySelector('output');
        if (outEl) outEl.textContent = fmt[k](v);
        renderOut();
        if (tab === 'soil') refreshMlCrops(150);
    });
    sbIn.addEventListener('change', e => {
        const r = e.target;
        if (!r.classList.contains('sl-num')) return;
        const k = r.dataset.k, s = S[tab];
        const mn = +r.min || 0, mx = +r.max || 100;
        let v = parseFloat(r.value);
        if (!Number.isFinite(v)) v = s[k];
        v = Math.min(mx, Math.max(mn, v));
        r.value = v;
        if (Math.abs((s[k] || 0) - v) > 1e-6) {
            r.dispatchEvent(new Event('input', { bubbles: true }));
        }
    });

    const render = () => {
        const t = T[lang];
        R.lang = lang;
        $$('[data-i]').forEach(e => {
            const k = e.dataset.i;
            if (t[k] !== undefined) e.textContent = t[k];
        });
        const LANG_NAMES = { en: 'English', te: 'తెలుగు', hi: 'हिन्दी' };
        $('#langLabel').textContent = LANG_NAMES[lang] || 'English';
        $$('#langMenu [data-lang]').forEach(li => li.setAttribute('aria-selected', String(li.dataset.lang === lang)));
        const navLabels = {
            dashboard: t.nd, voice: t.bv, disease: t.bl, soil: t.bs,
            fert: t.bf2, scheme: t.bsc, know: t.bk, about: t.na
        };
        $$('#sideNav .side-opt').forEach(b => {
            const lbl = navLabels[b.dataset.nav];
            if (lbl) { b.setAttribute('data-tooltip', lbl); b.setAttribute('aria-label', lbl); }
        });
        $('#themeLabel').textContent = R.dataset.theme === 'dark' ? t.ts : t.td;
        $('#phIn').placeholder = u('ty');
        const p = cq || t.pk[pk];
        $$('.pk').forEach(b => b.classList.toggle('on', !cq && b.dataset.pk === pk));
        $('#query').textContent = p.q;
        const modeTag = $('#phModeTag');
        if (modeTag) {
            const isLiveRes = !!(cq?.res);
            modeTag.classList.toggle('is-live', isLiveRes);
            modeTag.textContent = cq?.loading
                ? 'Live AI...'
                : isLiveRes
                    ? 'Live AI'
                    : cq?.err
                        ? 'Error'
                        : cq
                            ? 'Offline Match'
                            : 'Sample';
        }
        if (cq?.loading) {
            $('#scanTag').textContent = '...';
            $('#answer').innerHTML = renderLoading();
        } else if (cq?.err) {
            $('#scanTag').textContent = 'Error';
            $('#answer').innerHTML = renderError(cq.err);
        } else if (cq?.res) {
            $('#scanTag').textContent = cq.res.source_used || (on ? p.t : `${p.t} (${t.nf2})`);
            $('#answer').innerHTML = renderAgriResponseCard(cq.res);
        } else {
            $('#scanTag').textContent = on ? p.t : `${p.t} (${t.nf2})`;
            $('#answer').textContent = p.a;
        }
        $('#listenText').textContent = spk ? t.sp : t.ls;
        $('#sbListenTx').textContent = spk ? t.sb2 : t.lb;
        $('#verText').textContent = on ? t.vo : t.vf;
        $('#badgeText').textContent = on ? t.bo : t.bf;
        $('#dataText').textContent = on ? t.do : t.df;
        $('#sideNetTitle').textContent = on ? t.netOnSide : t.netOffSide;
        $('#sideNetSub').textContent = on ? t.netOnSub : t.netOffSub;
        $('#netLabelTop').textContent = on ? t.no : t.nf2;
        const phNl = $('#phNetLabel');
        if (phNl) phNl.textContent = on ? t.no : t.nf2;
        $$('.sb-badge').forEach(b => { b.textContent = on ? t.bo : t.sr; });
        renderView();
        renderDashIntel();
        syncAboutKbStat();
        syncVoiceUI();
    };

    const syncAboutKbStat = () => {
        const kbEl = $('#aboutKbCount');
        if (!kbEl) return;
        const count = Number(S.health?.chroma_docs || S.health?.chroma_documents) || 54;
        kbEl.textContent = lang === 'te'
            ? `${count} ICAR పత్రాలు`
            : lang === 'hi'
                ? `${count} ICAR दस्तावेज़`
                : `${count} ICAR Docs`;
    };

    let cloudWarmupStarted = false;
    let cloudWarmupPending = false;
    const runCloudWarmupPing = async () => {
        const remoteBase = String(window.AGRIVEDA_API_BASE || '').trim();
        const h = location.hostname || '';
        const isLocal = !h || h === 'localhost' || h === '127.0.0.1';
        if (cloudWarmupStarted || !remoteBase || isLocal || !on) return;
        cloudWarmupStarted = true;
        cloudWarmupPending = true;
        let slowToastShown = false;
        const slowTimer = setTimeout(() => {
            if (cloudWarmupPending) {
                slowToastShown = true;
                showToast('Waking up demo server (~45s on free tier)...');
            }
        }, 4000);
        try {
            const data = await apiJson('/api/health', { method: 'GET' }, 65000);
            cloudWarmupPending = false;
            clearTimeout(slowTimer);
            S.health = data;
            if (view === 'dashboard') renderDashIntel();
            syncAboutKbStat();
            if (slowToastShown) showToast('Server ready');
        } catch {
            cloudWarmupPending = false;
            clearTimeout(slowTimer);
        }
    };

    const probeHealth = async () => {
        if (cloudWarmupPending) return;
        try { S.health = await apiHealth(); } catch { S.health = null; }
        syncAboutKbStat();
    };

    let prevOnline = null;
    const renderNet = () => {
        on = navigator.onLine !== false ? 1 : 0;
        const netChanged = prevOnline !== null && prevOnline !== on;
        prevOnline = on;
        $('#preview')?.classList.toggle('off', !on);
        $('#netPillTop').classList.toggle('off', !on);
        $('#phNet')?.classList.toggle('off', !on);
        $('.side-status').classList.toggle('off', !on);
        $('#badgeIcon').setAttribute('href', on ? '#icon-wifi' : '#icon-offline');
        $('.r-on').classList.toggle('on', !!on);
        $('.r-off').classList.toggle('on', !on);
        const t = T[lang];
        $('.r-on .st').textContent = on ? t.sa : t.ss;
        $('.r-off .st').textContent = on ? t.ss : t.sa;
        render();
        if (netChanged) {
            showToast(on ? T[lang].toastOnline : T[lang].toastOffline);
        }
        if (on) probeHealth();
    };

    let currentAudio = null;
    let currentAudioUrl = null;
    let speakSeq = 0;

    const stopAudioPlayback = (rerender = false) => {
        speakSeq++;
        if (currentAudio) {
            try { currentAudio.onended = null; currentAudio.onerror = null; currentAudio.pause(); } catch { }
            currentAudio = null;
        }
        if (currentAudioUrl) {
            try { URL.revokeObjectURL(currentAudioUrl); } catch { }
            currentAudioUrl = null;
        }
        if ('speechSynthesis' in window) {
            try { speechSynthesis.cancel(); } catch { }
        }
        spk = 0;
        $('#listenBtn')?.classList.remove('speaking');
        $('#sbListen')?.classList.remove('speaking');
        if (rerender) render();
    };

    const playBrowserSpeech = (txt, seq) => {
        if (!('speechSynthesis' in window) || seq !== speakSeq) {
            if (seq === speakSeq) stopAudioPlayback(true);
            return;
        }
        try { speechSynthesis.cancel(); } catch { }
        const targetLang = T[lang].lang;
        const voices = typeof speechSynthesis.getVoices === 'function' ? speechSynthesis.getVoices() : [];
        const prefix = targetLang.split('-')[0].toLowerCase();
        const matchVoice = voices.find(v => v.lang && v.lang.toLowerCase() === targetLang.toLowerCase())
            || voices.find(v => v.lang && v.lang.toLowerCase().startsWith(prefix));
        const u2 = new SpeechSynthesisUtterance(txt);
        u2.lang = targetLang;
        if (matchVoice) u2.voice = matchVoice;
        u2.onend = u2.onerror = () => {
            if (seq === speakSeq) stopAudioPlayback(true);
        };
        speechSynthesis.speak(u2);
    };

    const say = async (txt, { auto = false } = {}) => {
        const cleanTxt = String(txt || '').trim();
        if (!cleanTxt) return;
        if (spk && !auto) {
            stopAudioPlayback(true);
            return;
        }
        stopAudioPlayback(false);
        const seq = ++speakSeq;
        spk = 1;
        $('#listenBtn')?.classList.add('speaking');
        $('#sbListen')?.classList.add('speaking');
        render();

        if (!on) {
            playBrowserSpeech(cleanTxt, seq);
            return;
        }
        try {
            const res = await fetch(apiUrl('/api/voice/speak'), {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ text: cleanTxt, language: lang })
            });
            if (seq !== speakSeq) return;
            if (!res.ok) throw new Error(`HTTP ${res.status}`);
            const mp3Blob = await res.blob();
            if (seq !== speakSeq) return;
            const objUrl = URL.createObjectURL(mp3Blob);
            currentAudioUrl = objUrl;
            const audio = new Audio(objUrl);
            currentAudio = audio;
            audio.onended = () => { if (seq === speakSeq) stopAudioPlayback(true); };
            audio.onerror = () => {
                if (seq !== speakSeq) return;
                if (currentAudioUrl) { try { URL.revokeObjectURL(currentAudioUrl); } catch { } currentAudioUrl = null; }
                currentAudio = null;
                playBrowserSpeech(cleanTxt, seq);
            };
            await audio.play();
        } catch (err) {
            if (seq !== speakSeq) return;
            if (err && (err.name === 'NotAllowedError' || /notallowed/i.test(String(err.message || '')))) {
                stopAudioPlayback(true);
                if (auto) showToast(u('voiceAutoplayToast'));
                return;
            }
            if (currentAudioUrl) { try { URL.revokeObjectURL(currentAudioUrl); } catch { } currentAudioUrl = null; }
            currentAudio = null;
            playBrowserSpeech(cleanTxt, seq);
        }
    };

    const kb = b => b > 1048576 ? (b / 1048576).toFixed(1) + ' MB' : Math.round(b / 1024) + ' KB';

    const processLeafFile = f => {
        if (!f) return;
        const url = URL.createObjectURL(f), im = new Image();
        im.onload = () => {
            URL.revokeObjectURL(url);
            const sc = Math.min(1, 480 / Math.max(im.width, im.height));
            const w = Math.round(im.width * sc), h = Math.round(im.height * sc);
            const cv = document.createElement('canvas');
            cv.width = w; cv.height = h;
            const cx = cv.getContext('2d');
            cx.drawImage(im, 0, 0, w, h);
            const px = cx.getImageData(0, 0, w, h).data;
            let g = 0, y = 0;
            for (let i = 0; i < px.length; i += 16) {
                if (px[i + 1] > px[i] + 12 && px[i + 1] > px[i + 2]) g++;
                else if (px[i] > px[i + 2] + 20) y++;
            }
            const spot = y > g * .35;
            const enc = q => cv.toBlob(bl => {
                if (bl.size > 78000 && q > .35) return enc(q - .15);
                const r = new FileReader();
                r.onload = async () => {
                    const resKey = spot ? 'paddy' : 'healthy';
                    const sizeInfo = `${kb(f.size)} → ${kb(bl.size)} (<80 KB)`;
                    S.disease = { mode: 'photo', img: r.result, info: sizeInfo, resKey, sample: 0, loading: true, error: null, apiRes: null };
                    cq = { q: `${f.name} (${kb(f.size)})`, t: `${kb(bl.size)} (<80 KB)`, loading: true };
                    navigate('disease');
                    render();
                    try {
                        const promptQ = lang === 'te'
                            ? 'ఈ పంట ఆకు ఫోటోను పరిశీలించి తెగులు, తీవ్రత మరియు నివారణ చర్యలు చెప్పండి.'
                            : lang === 'hi'
                                ? 'इस फसल की पत्ती की फोटो देखकर रोग, गंभीरता और उपचार के उपाय बताएं।'
                                : 'Identify the crop leaf disease, severity, and practical treatment steps from this photo.';
                        const apiRes = await apiChatUpload(bl, promptQ, (f.name || 'leaf').replace(/\.[^.]+$/, '') + '.jpg');
                        S.disease.loading = false;
                        S.disease.apiRes = apiRes;
                        cq = { q: `${f.name} (${kb(f.size)})`, t: apiRes.source_used, res: apiRes };
                    } catch (err) {
                        S.disease.loading = false;
                        S.disease.error = err?.message || 'Image diagnosis request failed';
                        cq = { q: `${f.name} (${kb(f.size)})`, t: 'Error', err: S.disease.error };
                        showToast(S.disease.error);
                    }
                    render();
                };
                r.readAsDataURL(bl);
            }, 'image/jpeg', q);
            enc(.68);
        };
        im.src = url;
    };

    $('#leafFile').addEventListener('change', e => {
        processLeafFile(e.target.files?.[0]);
        e.target.value = '';
    });

    sbIn.addEventListener('dragover', e => {
        const dz = e.target.closest('.drop');
        if (!dz) return;
        e.preventDefault();
        dz.classList.add('is-dragover');
    });
    sbIn.addEventListener('dragleave', e => {
        const dz = e.target.closest('.drop');
        if (dz && !dz.contains(e.relatedTarget)) dz.classList.remove('is-dragover');
    });
    sbIn.addEventListener('drop', e => {
        const dz = e.target.closest('.drop');
        if (!dz) return;
        e.preventDefault();
        dz.classList.remove('is-dragover');
        processLeafFile(e.dataTransfer?.files?.[0]);
    });

    const submitHeroChat = async v => {
        const reqId = ++apiReqSeq;
        cq = { q: v, t: 'AgriVeda', loading: true };
        render();
        try {
            const res = await apiChat(v);
            if (reqId !== apiReqSeq) return;
            cq = { q: v, t: res.source_used || 'agriveda', res };
        } catch (err) {
            if (!on) {
                const r = match(v);
                cq = { q: v, t: r.tag, a: r.a };
            } else {
                cq = { q: v, t: 'Error', err: err?.message || 'Unable to reach AgriVeda backend' };
            }
        }
        render();
    };

    $('#phCam').addEventListener('click', () => $('#leafFile').click());
    const runSpeechFallback = (btn, cb) => {
        if (!SR) {
            showToast(u('voiceUnsupported'));
            return;
        }
        const rc = new SR();
        rc.lang = T[lang].lang;
        rc.interimResults = true;
        rc.maxAlternatives = 1;
        voiceRec.state = 'recording';
        voiceRec.active = true;
        voiceRec.rec = rc;
        voiceRec.btn = btn;
        voiceRec.cb = cb || null;
        voiceRec.interim = '';
        syncVoiceUI();
        rc.onresult = ev => {
            let txt = '';
            let isFinal = false;
            for (let i = 0; i < ev.results.length; i++) {
                txt += ev.results[i][0].transcript;
                if (ev.results[i].isFinal) isFinal = true;
            }
            const clean = txt.trim();
            voiceRec.interim = clean;
            const formInp = btn.closest('form')?.querySelector('input[name=q], #phIn');
            if (formInp && clean) formInp.value = clean;
            syncVoiceUI();
            if (isFinal && clean) {
                const handler = voiceRec.cb;
                stopMic(false);
                if (formInp) formInp.value = '';
                if (handler) handler(clean, { fromVoice: true });
                else submitHeroChat(clean);
            }
        };
        rc.onerror = ev => {
            const code = ev?.error || '';
            stopMic(false);
            if (code !== 'aborted') {
                const msg = (code === 'not-allowed' || code === 'service-not-allowed')
                    ? u('voicePermDeniedToast')
                    : code === 'network'
                        ? u('voiceNetErr')
                        : u('voiceFail');
                showToast(msg);
            }
        };
        rc.onend = () => {
            if (voiceRec.active) stopMic(false);
        };
        try {
            rc.start();
        } catch {
            stopMic(false);
            showToast(u('voiceFail'));
        }
    };

    const runMic = async (btn, cb) => {
        if (voiceRec.state === 'transcribing') return;
        if (voiceRec.state === 'recording' || voiceRec.active) {
            stopMic(voiceRec.mediaRec ? false : true);
            return;
        }
        showVoiceToast('');
        stopAudioPlayback(false);

        const canCloudStt = !!on && !!(navigator.mediaDevices && navigator.mediaDevices.getUserMedia) && typeof MediaRecorder !== 'undefined';
        if (!canCloudStt) {
            runSpeechFallback(btn, cb);
            return;
        }

        let stream = null;
        try {
            stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        } catch (err) {
            const name = err?.name || '';
            if (name === 'NotAllowedError' || name === 'PermissionDeniedError' || name === 'SecurityError') {
                voiceRec.state = 'denied';
                syncVoiceUI();
                showToast(u('voicePermDeniedToast'));
                return;
            }
            runSpeechFallback(btn, cb);
            return;
        }

        const mimeCandidates = [
            ['audio/webm;codecs=opus', 'webm'],
            ['audio/webm', 'webm'],
            ['audio/mp4', 'mp4'],
            ['audio/ogg;codecs=opus', 'ogg'],
            ['audio/ogg', 'ogg']
        ];
        let chosenMime = '', chosenExt = 'webm';
        for (const [m, ext] of mimeCandidates) {
            if (typeof MediaRecorder.isTypeSupported !== 'function' || MediaRecorder.isTypeSupported(m)) {
                chosenMime = m; chosenExt = ext; break;
            }
        }

        let mr;
        try {
            mr = chosenMime ? new MediaRecorder(stream, { mimeType: chosenMime }) : new MediaRecorder(stream);
        } catch {
            try { stream.getTracks().forEach(t => t.stop()); } catch { }
            runSpeechFallback(btn, cb);
            return;
        }

        voiceRec.state = 'recording';
        voiceRec.active = true;
        voiceRec.stream = stream;
        voiceRec.mediaRec = mr;
        voiceRec.chunks = [];
        voiceRec._cancelled = false;
        voiceRec.btn = btn;
        voiceRec.cb = cb || null;
        voiceRec.interim = '';

        mr.ondataavailable = ev => {
            if (ev?.data && ev.data.size > 0) voiceRec.chunks.push(ev.data);
        };
        mr.onerror = () => {
            cleanupMediaStream();
            voiceRec.state = 'idle';
            voiceRec.active = false;
            syncVoiceUI();
            showToast(u('voiceFail'));
        };
        mr.onstop = async () => {
            const wasCancelled = voiceRec._cancelled;
            const recordedChunks = voiceRec.chunks.slice();
            const recordedMime = mr.mimeType || chosenMime || 'audio/webm';
            const handler = voiceRec.cb;
            cleanupMediaStream();
            voiceRec.active = false;
            voiceRec.interim = '';
            if (wasCancelled || !recordedChunks.length) {
                voiceRec.state = 'idle';
                voiceRec.btn = null;
                voiceRec.cb = null;
                syncVoiceUI();
                if (!wasCancelled) showToast(u('voiceEmptyToast'));
                return;
            }
            const blob = new Blob(recordedChunks, { type: recordedMime });
            voiceRec.state = 'transcribing';
            syncVoiceUI();
            try {
                const res = await apiVoiceTranscribe(blob, chosenExt);
                voiceRec.state = 'idle';
                voiceRec.btn = null;
                voiceRec.cb = null;
                syncVoiceUI();
                const transcript = (res?.text || '').trim();
                if (res?.empty || !transcript) {
                    showToast(u('voiceEmptyToast'));
                    return;
                }
                const formInp = btn?.closest?.('form')?.querySelector('input[name=q], #phIn');
                if (formInp) formInp.value = '';
                if (handler) handler(transcript, { fromVoice: true });
                else submitHeroChat(transcript);
            } catch {
                voiceRec.state = 'idle';
                voiceRec.btn = null;
                voiceRec.cb = null;
                syncVoiceUI();
                if (SR) runSpeechFallback(btn, handler);
                else showToast(u('voiceFail'));
            }
        };

        try {
            mr.start(250);
            startVoiceMeter(stream);
            voiceRec.maxTimer = setTimeout(() => stopMic(false), 15000);
            syncVoiceUI();
        } catch {
            cleanupMediaStream();
            voiceRec.state = 'error';
            voiceRec.active = false;
            syncVoiceUI();
            runSpeechFallback(btn, cb);
        }
    };

    $('#phMic').addEventListener('click', () => runMic($('#phMic')));

    const langBtn = $('#langBtn'), langMenu = $('#langMenu'), langDD = $('#langDD');
    const setLangMenu = open => {
        langMenu.hidden = !open;
        langBtn.setAttribute('aria-expanded', String(open));
    };
    langBtn.addEventListener('click', e => {
        e.stopPropagation();
        setLangMenu(langMenu.hidden);
    });
    $$('#langMenu [data-lang]').forEach(li => li.addEventListener('click', e => {
        e.stopPropagation();
        stopAudioPlayback(false);
        cq = null;
        lang = li.dataset.lang;
        try { localStorage.setItem('aa-lang-manual', lang); } catch { }
        setLangMenu(false);
        renderNet();
    }));
    document.addEventListener('click', e => {
        if (!langMenu.hidden && !langDD.contains(e.target)) setLangMenu(false);
        const spBtn = e.target.closest('[data-spark-range]');
        if (spBtn) {
            S.soil.sparkRange = spBtn.dataset.sparkRange === '3day' ? '3day' : 'today';
            if (view === 'tool' && tab === 'soil') renderOut();
        }
        const dynNav = e.target.closest('#dashIntelMount [data-nav]');
        if (dynNav) {
            e.preventDefault();
            navigate(dynNav.dataset.nav);
        }
    });
    const showSparkTip = pt => {
        const wrap = pt?.closest('.spark-wrap');
        const tip = wrap?.querySelector('.spark-tooltip');
        if (!tip) return;
        tip.textContent = `${pt.dataset.spLbl}: ${pt.dataset.spVal}`;
        tip.hidden = false;
    };
    const hideSparkTip = pt => {
        const tip = pt?.closest('.spark-wrap')?.querySelector('.spark-tooltip');
        if (tip) tip.hidden = true;
    };
    sbOut.addEventListener('mouseover', e => { const pt = e.target.closest('.spark-pt'); if (pt) showSparkTip(pt); });
    sbOut.addEventListener('mouseout', e => { const pt = e.target.closest('.spark-pt'); if (pt) hideSparkTip(pt); });
    sbOut.addEventListener('focusin', e => { const pt = e.target.closest('.spark-pt'); if (pt) showSparkTip(pt); });
    sbOut.addEventListener('focusout', e => { const pt = e.target.closest('.spark-pt'); if (pt) hideSparkTip(pt); });
    document.addEventListener('keydown', e => {
        if (e.key !== 'Escape') return;
        if (!langMenu.hidden) { setLangMenu(false); langBtn.focus(); }
        if (moreDrawer && !moreDrawer.hidden) { setMoreOpen(false); moreBtn?.focus(); }
    });

    addEventListener('online', renderNet);
    addEventListener('offline', renderNet);

    $$('.pk').forEach(b => b.addEventListener('click', () => { cq = null; pk = b.dataset.pk; render(); }));

    $('#phForm').addEventListener('submit', e => {
        e.preventDefault();
        const v = $('#phIn').value.trim();
        if (!v) return;
        $('#phIn').value = '';
        submitHeroChat(v);
    });

    $('#listenBtn').addEventListener('click', () => say(cq?.res?.direct_answer || $('#answer').textContent));
    $('#sbListen').addEventListener('click', () => { const t2 = sbSpeakText || sbText; if (t2) say(t2); });
    $('#voiceClear').addEventListener('click', () => {
        stopAudioPlayback(false);
        S.voice.msgs = [];
        renderView();
    });

    $$('[data-nav]').forEach(el => el.addEventListener('click', e => {
        e.preventDefault();
        const subfocus = el.dataset.subfocus;
        navigate(el.dataset.nav);
        if (subfocus === 'soil') {
            requestAnimationFrame(() => {
                const grp = $('#sbIn .soil-grp:nth-of-type(2)');
                grp?.scrollIntoView({ behavior: R.classList.contains('calm') ? 'auto' : 'smooth', block: 'center' });
            });
        }
    }));

    $$('[data-dock]').forEach(el => el.addEventListener('click', () => {
        navigate(el.dataset.dock);
    }));

    addEventListener('hashchange', applyHash);

    const initMotionPolish = () => {
        const reduced = () => R.classList.contains('calm') || matchMedia('(prefers-reduced-motion: reduce)').matches;
        const hero = $('.hero-bleed');
        if (hero) {
            let pRaf = 0;
            const onScroll = () => {
                if (pRaf || reduced()) return;
                pRaf = requestAnimationFrame(() => {
                    pRaf = 0;
                    const y = Math.min(24, Math.max(0, scrollY * 0.08));
                    hero.style.setProperty('--hero-parallax', `${y.toFixed(1)}px`);
                });
            };
            addEventListener('scroll', onScroll, { passive: true });
        }
        if (matchMedia('(hover: hover)').matches) {
            $$('.feature-card').forEach(card => {
                card.addEventListener('pointermove', e => {
                    if (reduced()) return;
                    const rect = card.getBoundingClientRect();
                    if (!rect.width || !rect.height) return;
                    const rx = ((e.clientY - rect.top) / rect.height - 0.5) * -4.2;
                    const ry = ((e.clientX - rect.left) / rect.width - 0.5) * 4.2;
                    card.style.setProperty('--tilt-x', `${rx.toFixed(2)}deg`);
                    card.style.setProperty('--tilt-y', `${ry.toFixed(2)}deg`);
                });
                card.addEventListener('pointerleave', () => {
                    card.style.setProperty('--tilt-x', '0deg');
                    card.style.setProperty('--tilt-y', '0deg');
                });
            });
        }
    };

    const initSessionUI = () => {
        if (!sessionUser?.name) return;
        const badge = $('#userBadge');
        const badgeName = $('#userBadgeName');
        const moreBar = $('#moreUserBar');
        const moreName = $('#moreUserName');
        if (badge && badgeName) {
            badgeName.textContent = sessionUser.name;
            badgeName.title = sessionUser.name;
            badge.hidden = false;
        }
        if (moreBar && moreName) {
            moreName.textContent = sessionUser.name;
            moreBar.hidden = false;
        }
        const performLogout = () => {
            try {
                localStorage.removeItem('agriveda_user');
                localStorage.removeItem('agriveda_token');
                localStorage.removeItem('aa-lang-manual');
            } catch { }
            location.href = 'login.html';
        };
        $('#logoutBtn')?.addEventListener('click', performLogout);
        $('#moreLogoutBtn')?.addEventListener('click', performLogout);
    };

    uiReady = true;
    initSessionUI();
    applyHash();
    renderNet();
    runCloudWarmupPing();
    initMotionPolish();
})();
