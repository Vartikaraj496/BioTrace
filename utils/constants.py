"""Constants, material profiles, SDGs, and clearly separated literature & demo datasets."""

MATERIALS = ["Paper", "Plastic", "Organic Waste"]

MATERIAL_COLORS = {
    "Paper": "#D97706",          # Warm amber/kraft
    "Plastic": "#475569",        # Cool synthetic slate
    "Organic Waste": "#2D6A4F",  # Deep forest green
}

# Curated genuine real-world photographs stored locally under assets/photos/ for offline use.
# These are reference material photographs (NOT captures from the user's actual experiment).
REFERENCE_PHOTOS = {
    "Organic Waste": [
        {
            "filename": "organic_banana_peel.jpg",
            "stage": "Fresh Material",
            "caption": "Reference photo: Real banana peel (fresh organic material)",
            "source": "Wikimedia Commons (CC BY-SA 4.0)",
        },
        {
            "filename": "organic_veg_scraps.jpg",
            "stage": "Fruit & Vegetable Scraps",
            "caption": "Reference photo: Vegetable and fruit scraps prior to soil breakdown",
            "source": "Wikimedia Commons (CC BY-SA 4.0)",
        },
        {
            "filename": "organic_compost_soil.jpg",
            "stage": "Composting in Soil",
            "caption": "Reference photo: Organic scraps placed in soil undergoing active composting",
            "source": "Wikimedia Commons (CC BY 2.0)",
        },
        {
            "filename": "organic_decomposing.jpg",
            "stage": "Decomposition Stage",
            "caption": "Reference photo: Real decomposing banana peel on moist soil",
            "source": "Wikimedia Commons (CC BY-SA 3.0)",
        },
    ],
    "Paper": [
        {
            "filename": "paper_uncoated_strips.jpg",
            "stage": "Uncoated Paper Strips",
            "caption": "Reference photo: Uncoated paper strips (cellulosic baseline)",
            "source": "Wikimedia Commons (CC BY 2.0)",
        },
        {
            "filename": "paper_moist_soil.jpg",
            "stage": "On Moist Soil",
            "caption": "Reference photo: Uncoated paper fibre placed on moist soil",
            "source": "Wikimedia Commons (CC BY 2.0)",
        },
        {
            "filename": "paper_texture.jpg",
            "stage": "Texture & Physical Change",
            "caption": "Reference photo: Uncoated kraft paper texture and surface creasing",
            "source": "Wikimedia Commons (CC BY 2.0)",
        },
    ],
    "Plastic": [
        {
            "filename": "plastic_ldpe_film.jpg",
            "stage": "LDPE Film",
            "caption": "Reference photo: Conventional LDPE (04) plastic film material",
            "source": "Wikimedia Commons (CC BY-SA 4.0)",
        },
        {
            "filename": "plastic_in_soil.jpg",
            "stage": "Plastic in Soil",
            "caption": "Reference photo: Polyethylene plastic film placed over soil",
            "source": "Wikimedia Commons / USDA (Public Domain)",
        },
        {
            "filename": "plastic_clear_film.jpg",
            "stage": "Unchanged Polymer",
            "caption": "Reference photo: Unchanged clear conventional polyethylene film",
            "source": "Wikimedia Commons (Public Domain)",
        },
    ],
}

CHANGE_LEVELS = [
    "Not Assessed",
    "No Visible Change",
    "Slight / Surface Change",
    "Moderate Change",
    "Significant Breakdown",
]

CHANGE_LEVEL_SCORE = {
    "Not Assessed": None,
    "No Visible Change": 0,
    "Slight / Surface Change": 1,
    "Moderate Change": 2,
    "Significant Breakdown": 3,
}

DEFAULT_CONFIG = {
    "project_title": "Rate of Biodegradation of Paper vs Plastic vs Organic Waste",
    "project_subtitle": "Biodegradation Monitoring and Analysis System",
    "objective": (
        "To observe, record, and compare the short-term (~7 days) biodegradation behaviour "
        "of Paper, Plastic, and Organic Waste under local environmental conditions, while clearly "
        "separating actual recorded experimental findings from illustrative demonstration data and published literature."
    ),
    "duration_days": "7",
    "start_date": "",
    "location": "",
    "soil_type": "",
    "container_setup": "",
    "paper_setup_note": "Observed under ambient/experimental conditions; entered only when recorded.",
    "plastic_setup_note": "Observed under ambient/experimental conditions; entered only when recorded.",
    "organic_setup_note": "Buried in soil for the ~7-day observation period.",
    "researcher_names": "",
    "institution": "",
}

# Literature-based scientific context — NEVER presented as experimental results
LITERATURE_PROFILES = {
    "Paper": {
        "initial_characteristics": "Cellulosic wood/plant fibre sheet (~10 g baseline strip), porous and hygroscopic unless coated.",
        "composition": "Cellulose fibres derived from wood pulp or recycled plant fibres, often with sizing agents or mild fillers.",
        "biodegradability": "Biodegradable under moist, microbially active conditions via fungal and bacterial cellulase enzymes.",
        "biodegradation_behaviour": (
            "Absorbs ambient moisture and softens at margins initially; enzymatic hydrolysis of beta-1,4-glycosidic "
            "cellulose bonds accelerates only when kept continuously damp in microbe-rich soil."
        ),
        "scientific_explanation": (
            "Cellulose polymers are crystalline and water-insoluble, so dry or intermittently moist paper resists rapid "
            "breakdown over just 7 days. Over multi-week soil burial, cellulolytic fungi (e.g., Trichoderma) and bacteria "
            "cleave cellulose chains into glucose units."
        ),
        "expected_7day": (
            "Limited visible degradation over 7 days unless kept continuously damp in microbe-rich soil; "
            "surface softening, water absorption, or slight discolouration may occur depending on moisture."
        ),
        "long_term_timeframe": "Typically 2 to 6 weeks in active compost/soil; longer in dry or landfill conditions.",
        "source": "U.S. EPA (Advancing Sustainable Materials Management) & standard environmental science references.",
    },
    "Plastic": {
        "initial_characteristics": "Synthetic polymer film strip (~10 g baseline), smooth, hydrophobic, non-porous, and flexible.",
        "composition": "Synthetic high-molecular-weight polymers (e.g., polyethylene, polypropylene, PET) linked by strong C-C bonds.",
        "biodegradability": "Non-biodegradable within short environmental timeframes; highly resistant to microbial enzymatic attack.",
        "biodegradation_behaviour": (
            "Remains chemically and structurally inert over 7 days. Hydrophobic surfaces prevent water penetration and "
            "microbial biofilm enzymatic cleavage under short-term ambient conditions."
        ),
        "scientific_explanation": (
            "High molecular weight, extreme hydrophobicity, lack of hydrolysable functional groups (in polyolefins), and "
            "high bond dissociation energy of carbon-carbon backbones prevent rapid microbial assimilation. Over decades, "
            "UV photo-oxidation causes brittle fragmentation into microplastics rather than rapid mineralization."
        ),
        "expected_7day": (
            "No visible biodegradation expected within 7 days. Any observed change is typically limited to "
            "surface dust/soil adherence rather than polymer breakdown."
        ),
        "long_term_timeframe": "Decades to centuries (often estimated at 20–500+ years depending on polymer, UV exposure, and environment), fragmenting into microplastics rather than fully mineralizing.",
        "source": "UNEP (Single-Use Plastics Roadmap) & NOAA Marine Debris Program.",
    },
    "Organic Waste": {
        "initial_characteristics": "Fresh vegetable/fruit peel waste (~50 g baseline), high moisture content, soft cellular tissue.",
        "composition": "Fresh plant/food residues rich in water, simple sugars, starches, proteins, pectin, and soft hemicellulose.",
        "biodegradability": "Readily biodegradable by native soil bacteria, actinomycetes, fungi, and detritivores.",
        "biodegradation_behaviour": (
            "When buried in moist soil, rapid moisture exchange and microbial colonization begin within 2–3 days, "
            "producing browning, tissue softening, fungal mycelia, and partial mass loss over 7 days."
        ),
        "scientific_explanation": (
            "High water activity and abundant soluble carbohydrates/amino acids provide an immediately accessible energy "
            "source for soil heterotrophic microbes. Extracellular enzymes break down pectin and soft cell walls rapidly, "
            "releasing CO2 and water—though complete conversion into stable humus takes several weeks."
        ),
        "expected_7day": (
            "When buried in moist soil, initial biological activity (darkening, softening, moisture loss/release, "
            "odour changes, or visible fungal mycelia) commonly begins within the first week, though complete mineralization takes longer."
        ),
        "long_term_timeframe": "Initial breakdown in days to weeks; full composting/humification typically 4–12 weeks depending on C:N ratio, aeration, moisture, and temperature.",
        "source": "FAO (On-Farm Composting Methods) & U.S. EPA Composting Guidelines.",
    },
}

LITERATURE_REFERENCES = [
    {
        "title": "U.S. EPA — Composting at Home & Sustainable Materials Management",
        "detail": "Guidance on organic matter decomposition conditions (moisture, aeration, C:N ratio) and municipal solid waste material categories.",
        "url": "https://www.epa.gov/recycle/composting-home",
    },
    {
        "title": "UNEP — Single-Use Plastics: A Roadmap for Sustainability",
        "detail": "Global assessment of conventional plastic persistence, environmental accumulation, and policy alternatives.",
        "url": "https://www.unep.org/resources/report/single-use-plastics-roadmap-sustainability",
    },
    {
        "title": "NOAA — Marine Debris & Polymer Persistence Overview",
        "detail": "Reference data on long-term persistence and fragmentation of synthetic polymers into microplastics.",
        "url": "https://marinedebris.noaa.gov/",
    },
    {
        "title": "FAO — On-Farm Composting Methods",
        "detail": "Microbial succession, mesophilic/thermophilic phases, and decomposition timelines for organic substrates.",
        "url": "https://www.fao.org/3/y5104e/y5104e00.htm",
    },
]

SDG_CONNECTIONS = [
    {
        "number": "SDG 12",
        "title": "Responsible Consumption and Production",
        "color": "#BF8B2E",
        "summary": "Promotes waste reduction, source segregation, recycling, and shifting away from persistent single-use packaging.",
        "project_link": "Comparing degradation timelines demonstrates why persistent plastics require reduction/reuse while organics can be returned safely to soil.",
    },
    {
        "number": "SDG 13",
        "title": "Climate Action",
        "color": "#3F7E44",
        "summary": "Diverting organic waste from anaerobic landfills to aerobic composting reduces methane (CH4), a potent greenhouse gas.",
        "project_link": "Proper soil/compost management of organic waste supports circular carbon cycling and lowers landfill emissions.",
    },
    {
        "number": "SDG 14",
        "title": "Life Below Water",
        "color": "#0A97D9",
        "summary": "Prevents persistent plastics from entering rivers and oceans, where they fragment into microplastics and harm aquatic organisms.",
        "project_link": "Highlights the persistence contrast between synthetic polymers and biodegradable materials over short observation windows.",
    },
    {
        "number": "SDG 15",
        "title": "Life on Land",
        "color": "#56C02B",
        "summary": "Protects terrestrial ecosystems and soil biodiversity by returning nutrients via compost while preventing soil plastic pollution.",
        "project_link": "Soil burial of organic waste illustrates active interaction with soil microbes compared to inert plastic residues.",
    },
]

# Default seed values for the separate editable Demo SQLite database (data/biotrace_demo.db).
# These are NEVER mixed into the Actual Experiment database (data/biotrace.db).
DEMO_CONFIG = {
    **DEFAULT_CONFIG,
    "start_date": "2026-12-01",
    "location": "College EVS Garden Plot",
    "soil_type": "Moist Garden Loamy Soil, ~10 cm burial depth for organic sample",
    "container_setup": "3 labelled test setups: buried Organic Waste + monitored Paper & Plastic samples",
    "paper_setup_note": "Uncoated paper strip kept under ambient/damp exposure conditions.",
    "plastic_setup_note": "Conventional LDPE plastic strip monitored under identical 7-day window.",
    "organic_setup_note": "Vegetable/fruit peel scraps buried in moist loamy soil for 7 days.",
    "researcher_names": "EVS Project Team",
    "institution": "Department of Environmental Studies",
}

DEMO_OBSERVATIONS = [
    # --- ORGANIC WASTE (Days 1 to 7): Gradual visible decomposition ---
    {
        "material": "Organic Waste",
        "day_number": 1,
        "observation_date": "2026-12-01",
        "colour_change": "Fresh natural green and orange peel tones",
        "texture_change": "Firm, crisp, and hydrated",
        "physical_appearance": "Intact vegetable peel pieces placed and buried in moist garden soil.",
        "mass_grams": 50.0,
        "is_initial_mass": 1,
        "change_level": "No Visible Change",
        "remarks": "Baseline Day 1 measurement prior to burial in loamy soil.",
    },
    {
        "material": "Organic Waste",
        "day_number": 2,
        "observation_date": "2026-12-02",
        "colour_change": "Slight dulling along freshly cut margins",
        "texture_change": "Mild softening at cut edges; core still firm",
        "physical_appearance": "Surface slightly damp from soil contact; minimal visible breakdown.",
        "mass_grams": 48.8,
        "is_initial_mass": 0,
        "change_level": "Slight / Surface Change",
        "remarks": "Early moisture equilibration and minor edge softening.",
    },
    {
        "material": "Organic Waste",
        "day_number": 3,
        "observation_date": "2026-12-03",
        "colour_change": "Light brown patches spreading inward from edges",
        "texture_change": "Noticeably softer and more pliable",
        "physical_appearance": "Fine soil particles adhering to moistened peel surfaces; early discoloration.",
        "mass_grams": 46.5,
        "is_initial_mass": 0,
        "change_level": "Slight / Surface Change",
        "remarks": "Initial microbial softening and browning observed.",
    },
    {
        "material": "Organic Waste",
        "day_number": 4,
        "observation_date": "2026-12-04",
        "colour_change": "Medium-dark brown mottling across ~50% of surface",
        "texture_change": "Soft and spongy; yields under light pressure",
        "physical_appearance": "Fine white fungal filaments visible near peel crevices; slight shrinkage.",
        "mass_grams": 43.2,
        "is_initial_mass": 0,
        "change_level": "Moderate Change",
        "remarks": "Visible fungal mycelia indicating active soil microbial colonization.",
    },
    {
        "material": "Organic Waste",
        "day_number": 5,
        "observation_date": "2026-12-05",
        "colour_change": "Dark brown throughout most fragments",
        "texture_change": "Mushy and fragile along thinner peel layers",
        "physical_appearance": "Partial fragmentation into smaller pieces; mild earthy compost aroma.",
        "mass_grams": 39.8,
        "is_initial_mass": 0,
        "change_level": "Moderate Change",
        "remarks": "Continued enzymatic softening and tissue collapse.",
    },
    {
        "material": "Organic Waste",
        "day_number": 6,
        "observation_date": "2026-12-06",
        "colour_change": "Deep brown to blackish-brown hues",
        "texture_change": "Very soft, tearing easily upon gentle uncovering",
        "physical_appearance": "Marked volume reduction and blending of outer residues with surrounding soil.",
        "mass_grams": 36.4,
        "is_initial_mass": 0,
        "change_level": "Significant Breakdown",
        "remarks": "Strong physical disintegration; soil-organic boundary blurring.",
    },
    {
        "material": "Organic Waste",
        "day_number": 7,
        "observation_date": "2026-12-07",
        "colour_change": "Dark humic brown/blackish residues",
        "texture_change": "Heavily decomposed, pulpy, and crumbly",
        "physical_appearance": "Substantial shrinkage and partial fragmentation; tough fibrous bits still identifiable.",
        "mass_grams": 33.5,
        "is_initial_mass": 0,
        "change_level": "Significant Breakdown",
        "remarks": "~33% illustrative mass loss over 7 days (partial decomposition + moisture loss; full humification requires weeks).",
    },
    # --- PAPER (Days 1 to 7): Limited physical changes ---
    {
        "material": "Paper",
        "day_number": 1,
        "observation_date": "2026-12-01",
        "colour_change": "Original clean off-white / kraft tone",
        "texture_change": "Dry, crisp, and stiff",
        "physical_appearance": "Intact uncoated paper strip with sharp edges.",
        "mass_grams": 10.0,
        "is_initial_mass": 1,
        "change_level": "No Visible Change",
        "remarks": "Baseline Day 1 measurement.",
    },
    {
        "material": "Paper",
        "day_number": 2,
        "observation_date": "2026-12-02",
        "colour_change": "Unchanged",
        "texture_change": "Slightly less crisp due to ambient humidity",
        "physical_appearance": "Fully intact strip; no visible tearing or staining.",
        "mass_grams": 10.0,
        "is_initial_mass": 0,
        "change_level": "No Visible Change",
        "remarks": "Negligible change after 48 hours.",
    },
    {
        "material": "Paper",
        "day_number": 3,
        "observation_date": "2026-12-03",
        "colour_change": "Very faint dulling along outer margins",
        "texture_change": "Mildly pliable when bent",
        "physical_appearance": "Structurally intact; surface fibres remain cohesive.",
        "mass_grams": 9.9,
        "is_initial_mass": 0,
        "change_level": "No Visible Change",
        "remarks": "Minor moisture response only.",
    },
    {
        "material": "Paper",
        "day_number": 4,
        "observation_date": "2026-12-04",
        "colour_change": "Slight beige/soil tint at lower corner",
        "texture_change": "Slightly damp and softened at corners",
        "physical_appearance": "No holes or fragmentation; sheet remains whole.",
        "mass_grams": 10.1,
        "is_initial_mass": 0,
        "change_level": "Slight / Surface Change",
        "remarks": "Slight mass uptick (+0.1 g) reflects ambient moisture absorption, not mass generation.",
    },
    {
        "material": "Paper",
        "day_number": 5,
        "observation_date": "2026-12-05",
        "colour_change": "Faint dulling and minor surface spotting",
        "texture_change": "Slightly limp at edges; centre remains intact",
        "physical_appearance": "Corners slightly curled; overall dimensions preserved.",
        "mass_grams": 9.9,
        "is_initial_mass": 0,
        "change_level": "Slight / Surface Change",
        "remarks": "Very limited surface weathering.",
    },
    {
        "material": "Paper",
        "day_number": 6,
        "observation_date": "2026-12-06",
        "colour_change": "Light yellowish-grey tint along damp edges",
        "texture_change": "Softened margins, minor edge fraying",
        "physical_appearance": "Intact sheet with minor edge wear; no significant structural breakdown.",
        "mass_grams": 9.8,
        "is_initial_mass": 0,
        "change_level": "Slight / Surface Change",
        "remarks": "Cellulose structure largely intact.",
    },
    {
        "material": "Paper",
        "day_number": 7,
        "observation_date": "2026-12-07",
        "colour_change": "Slightly dulled with minor earthy staining on edges",
        "texture_change": "Softened slightly along borders, still holds shape",
        "physical_appearance": "Structurally intact strip; only minor physical softening observed over 7 days.",
        "mass_grams": 9.7,
        "is_initial_mass": 0,
        "change_level": "Slight / Surface Change",
        "remarks": "~3% minor mass change; demonstrates that paper requires multi-week moist burial for true biodegradation.",
    },
    # --- PLASTIC (Days 1 to 7): Little to no significant visible change ---
    {
        "material": "Plastic",
        "day_number": 1,
        "observation_date": "2026-12-01",
        "colour_change": "Original clear/translucent polymer finish",
        "texture_change": "Smooth, non-porous, and flexible",
        "physical_appearance": "Intact synthetic plastic film strip.",
        "mass_grams": 10.0,
        "is_initial_mass": 1,
        "change_level": "No Visible Change",
        "remarks": "Baseline Day 1 measurement.",
    },
    {
        "material": "Plastic",
        "day_number": 2,
        "observation_date": "2026-12-02",
        "colour_change": "Unchanged",
        "texture_change": "Smooth and water-repellent",
        "physical_appearance": "Completely intact; moisture beads on surface.",
        "mass_grams": 10.0,
        "is_initial_mass": 0,
        "change_level": "No Visible Change",
        "remarks": "No visible change.",
    },
    {
        "material": "Plastic",
        "day_number": 3,
        "observation_date": "2026-12-03",
        "colour_change": "Unchanged",
        "texture_change": "Smooth and elastic",
        "physical_appearance": "Minor surface dust only; no cracking, dulling, or tearing.",
        "mass_grams": 10.0,
        "is_initial_mass": 0,
        "change_level": "No Visible Change",
        "remarks": "Polymer surface remains unaffected.",
    },
    {
        "material": "Plastic",
        "day_number": 4,
        "observation_date": "2026-12-04",
        "colour_change": "Unchanged",
        "texture_change": "Smooth and unchanged",
        "physical_appearance": "No microbial biofilm or physical deterioration visible.",
        "mass_grams": 10.0,
        "is_initial_mass": 0,
        "change_level": "No Visible Change",
        "remarks": "Hydrophobic surface resists biological attack.",
    },
    {
        "material": "Plastic",
        "day_number": 5,
        "observation_date": "2026-12-05",
        "colour_change": "Unchanged",
        "texture_change": "Smooth, retains full flexibility",
        "physical_appearance": "Intact edges and tensile integrity.",
        "mass_grams": 10.0,
        "is_initial_mass": 0,
        "change_level": "No Visible Change",
        "remarks": "Zero visible degradation.",
    },
    {
        "material": "Plastic",
        "day_number": 6,
        "observation_date": "2026-12-06",
        "colour_change": "Unchanged",
        "texture_change": "Smooth and non-absorbent",
        "physical_appearance": "Identical to Day 1 baseline appearance.",
        "mass_grams": 10.0,
        "is_initial_mass": 0,
        "change_level": "No Visible Change",
        "remarks": "No structural or mass change detected.",
    },
    {
        "material": "Plastic",
        "day_number": 7,
        "observation_date": "2026-12-07",
        "colour_change": "Unchanged",
        "texture_change": "Smooth, flexible, and intact",
        "physical_appearance": "No visible biodegradation or mass change over the 7-day observation period.",
        "mass_grams": 10.0,
        "is_initial_mass": 0,
        "change_level": "No Visible Change",
        "remarks": "Confirms high short-term environmental persistence of conventional plastics.",
    },
]

DEMO_ENV_READINGS = [
    {
        "day_number": 1,
        "reading_date": "2026-12-01",
        "material_scope": "All / General Setup",
        "temperature_c": 26.2,
        "moisture_pct": 51.0,
        "moisture_note": "Moist garden loam",
        "microbial_activity": "Baseline soil flora expected (no visible colonies yet)",
        "soil_condition": "Loose, well-aerated loamy soil",
        "notes": "Day 1 baseline environmental conditions recorded.",
    },
    {
        "day_number": 2,
        "reading_date": "2026-12-02",
        "material_scope": "All / General Setup",
        "temperature_c": 26.5,
        "moisture_pct": 52.0,
        "moisture_note": "Moderately moist",
        "microbial_activity": "Early microbial acclimation around buried organic waste",
        "soil_condition": "Loose loam retaining initial moisture",
        "notes": "Stable mild daytime temperature.",
    },
    {
        "day_number": 3,
        "reading_date": "2026-12-03",
        "material_scope": "Organic Waste",
        "temperature_c": 27.0,
        "moisture_pct": 54.0,
        "moisture_note": "Damp soil around organic sample",
        "microbial_activity": "Early bacterial/fungal softening on organic margins",
        "soil_condition": "Dark, moist, crumbly soil",
        "notes": "Moisture released from fresh organic tissues slightly increased local dampness.",
    },
    {
        "day_number": 4,
        "reading_date": "2026-12-04",
        "material_scope": "Organic Waste",
        "temperature_c": 27.6,
        "moisture_pct": 56.0,
        "moisture_note": "Moist and humid micro-environment",
        "microbial_activity": "Fine white fungal hyphae visible near buried peels",
        "soil_condition": "Slightly warmer aerated loam",
        "notes": "Peak mid-week microbial colonization observed.",
    },
    {
        "day_number": 5,
        "reading_date": "2026-12-05",
        "material_scope": "All / General Setup",
        "temperature_c": 26.8,
        "moisture_pct": 53.0,
        "moisture_note": "Moist to touch",
        "microbial_activity": "Active fungal patches on organic waste; none on plastic",
        "soil_condition": "Friable soil with mild earthy smell",
        "notes": "Ambient humidity remained favourable for soil microbes.",
    },
    {
        "day_number": 6,
        "reading_date": "2026-12-06",
        "material_scope": "Organic Waste",
        "temperature_c": 26.3,
        "moisture_pct": 50.0,
        "moisture_note": "Moderately moist",
        "microbial_activity": "Sustained microbial decomposition & small soil detritivores",
        "soil_condition": "Darker humic tint immediately around organic sample",
        "notes": "Slight natural drying towards Day 6.",
    },
    {
        "day_number": 7,
        "reading_date": "2026-12-07",
        "material_scope": "All / General Setup",
        "temperature_c": 25.9,
        "moisture_pct": 48.5,
        "moisture_note": "Slightly damp loam",
        "microbial_activity": "Visible colonization on organic remnants; minimal on paper; absent on plastic",
        "soil_condition": "Aerated, crumbly garden loam",
        "notes": "Day 7 final environmental reading.",
    },
]
