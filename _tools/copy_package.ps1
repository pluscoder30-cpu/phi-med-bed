# MED-BED consolidation copy script
# Copies every frequency-healing / genome-datalink item found across C:\Users\delta\brain
# into med-bed/ (one canonical copy each, no duplicates). Originals are NOT touched.
# Every copy operation is logged to _tools\COPY_MANIFEST.tsv

$ErrorActionPreference = 'Stop'
$MB      = 'C:\Users\delta\brain\v6\research\32_PHI_PHYSICS\med-bed'
$RES     = 'C:\Users\delta\brain\v6\research'
$PHI     = "$RES\32_PHI_PHYSICS"
$ANN     = "$RES\25_ANNIKA_ARCHIVED"
$LOG     = "$MB\_tools\COPY_MANIFEST.tsv"
"STATUS`tDEST`tSOURCE" | Set-Content -LiteralPath $LOG -Encoding utf8

function New-Buckets {
    param([string[]]$buckets)
    foreach ($b in $buckets) {
        $p = Join-Path $MB $b
        if (-not (Test-Path -LiteralPath $p)) { New-Item -ItemType Directory -Path $p -Force | Out-Null }
    }
}

$buckets = @(
 '01_ARK_EXISTING_MED_BED_DESIGN\ark_decks','01_ARK_EXISTING_MED_BED_DESIGN\devices','01_ARK_EXISTING_MED_BED_DESIGN\audio',
 '02_CORE_FREQUENCY_PROTOCOLS\root_docs','02_CORE_FREQUENCY_PROTOCOLS\code','02_CORE_FREQUENCY_PROTOCOLS\physics_laws','02_CORE_FREQUENCY_PROTOCOLS\integration',
 '03_DICTIONARY_MEDICINE\phi_medicine','03_DICTIONARY_MEDICINE\phi_biology','03_DICTIONARY_MEDICINE\phi_body_systems','03_DICTIONARY_MEDICINE\phi_sound_music','03_DICTIONARY_MEDICINE\applied','03_DICTIONARY_MEDICINE\cs_frequency_prescription',
 '04_GENOME_DATA\nucleotide_genomes','04_GENOME_DATA\gene_expression','04_GENOME_DATA\geo_curative','04_GENOME_DATA\frequency_gene_mapping','04_GENOME_DATA\phi_genome_simulations',
 '05_CURATIVE_DESIGN_PRECISION_MEDICINE\master','05_CURATIVE_DESIGN_PRECISION_MEDICINE\per_disease',
 '06_TOOTH_FREQUENCY_RESEARCH\root_docs','06_TOOTH_FREQUENCY_RESEARCH\01_local_inventory','06_TOOTH_FREQUENCY_RESEARCH\02_local_datasets','06_TOOTH_FREQUENCY_RESEARCH\03_open_source_datasets','06_TOOTH_FREQUENCY_RESEARCH\04_literature_validated','06_TOOTH_FREQUENCY_RESEARCH\05_mouth_simulation','06_TOOTH_FREQUENCY_RESEARCH\06_meta_synthesis','06_TOOTH_FREQUENCY_RESEARCH\07_regrowth','06_TOOTH_FREQUENCY_RESEARCH\08_plague_frequency_research',
 '07_ANNIKA_ARCHIVE_SALVAGE\scanners','07_ANNIKA_ARCHIVE_SALVAGE\scan_records','07_ANNIKA_ARCHIVE_SALVAGE\device_data',
 '08_ANCIENT_FREQUENCY_RESEARCH\civilizations','08_ANCIENT_FREQUENCY_RESEARCH\synthesis','08_ANCIENT_FREQUENCY_RESEARCH\code','08_ANCIENT_FREQUENCY_RESEARCH\healing_protocols_compilation',
 '09_BIOGENIC_HEALING_FIELD\production','09_BIOGENIC_HEALING_FIELD\tests','09_BIOGENIC_HEALING_FIELD\results',
 '10_AGENT_HEALING_PROTOCOLS\gaia_unity',
 '11_TESTING_RESULTS\FREQUENCY_TESTING_RESULTS','11_TESTING_RESULTS\FREQUENCY_ANALYSIS_RESULTS','11_TESTING_RESULTS\FREQUENCY_ENERGY_COLLECTION_RESULTS','11_TESTING_RESULTS\GOLDEN_AGE_WATER_TEST_RESULTS','11_TESTING_RESULTS\MUSCLE_NOURISHMENT_PROTOCOLS_V4','11_TESTING_RESULTS\MUSCLE_NOURISHMENT_PROTOCOLS_V5','11_TESTING_RESULTS\EMF_1000PERSON_SURVEY','11_TESTING_RESULTS\CELL_MUSCLE_ENHANCEMENT_RESULTS','11_TESTING_RESULTS\SGAMP_SQUID_AXON','11_TESTING_RESULTS\BBBC021_CELL_MORPHOLOGY',
 '12_AUDIO_ASSETS\frequency_audio',
 '13_IMMORTALITY_REGISTER',
 '14_EM_FIELD_DEVICE_PHYSICS',
 '15_FREQUENCY_REVOLUTIONS',
 '_tools'
)
New-Buckets $buckets

function Copy-File-Logged {
    param([string]$src,[string]$destRel)
    $dest = Join-Path $MB $destRel
    try {
        Copy-Item -LiteralPath $src -Destination $dest -Force
        "OK`t$destRel`t$src" | Add-Content -LiteralPath $LOG -Encoding utf8
    } catch { "ERR`t$destRel`t$src" | Add-Content -LiteralPath $LOG -Encoding utf8 }
}

function Copy-Dir-Logged {
    param([string]$src,[string]$destRel,[string[]]$excludeFiles=@(),[string[]]$excludeDirs=@())
    $dest = Join-Path $MB $destRel
    try {
        $args = @($src, $dest, '/E','/NFL','/NDL','/NJH','/NJS','/NP')
        if ($excludeFiles.Count -gt 0) { foreach($f in $excludeFiles){ $args += @('/XF', $f) } }
        if ($excludeDirs.Count  -gt 0) { foreach($d in $excludeDirs){  $args += @('/XD', $d) } }
        robocopy @args | Out-Null
        $code = $LASTEXITCODE
        if ($code -le 7) { "OK[`$rc=$code]`t$destRel (dir)`t$src" | Add-Content -LiteralPath $LOG -Encoding utf8 }
        else { "ERR[`$rc=$code]`t$destRel (dir)`t$src" | Add-Content -LiteralPath $LOG -Encoding utf8 }
    } catch { "ERR`t$destRel (dir)`t$src" | Add-Content -LiteralPath $LOG -Encoding utf8 }
}

# ============ 01_ARK_EXISTING_MED_BED_DESIGN ============
$ark = "$PHI\FUTURISTIC_DESIGN\PHI_ARK_SHIP"
Copy-File-Logged "$ark\37_HEALING_DECK.md"                      '01_ARK_EXISTING_MED_BED_DESIGN\ark_decks\37_HEALING_DECK.md'
Copy-File-Logged "$ark\54_FREQUENCY_BIOFIELD_REGENERATOR.md"    '01_ARK_EXISTING_MED_BED_DESIGN\ark_decks\54_FREQUENCY_BIOFIELD_REGENERATOR.md'
Copy-File-Logged "$ark\36_MEDICAL_DECK.md"                      '01_ARK_EXISTING_MED_BED_DESIGN\ark_decks\36_MEDICAL_DECK.md'
Copy-File-Logged "$ark\38_MEDICAL_DRONE_BAY.md"                 '01_ARK_EXISTING_MED_BED_DESIGN\ark_decks\38_MEDICAL_DRONE_BAY.md'
Copy-File-Logged "$ark\39_MEDICAL_BOM.md"                       '01_ARK_EXISTING_MED_BED_DESIGN\ark_decks\39_MEDICAL_BOM.md'
Copy-File-Logged "$ark\43_MEMORY_ENTRAINMENT_VAULT.md"          '01_ARK_EXISTING_MED_BED_DESIGN\ark_decks\43_MEMORY_ENTRAINMENT_VAULT.md'
Copy-File-Logged "$ark\16_LIFE_SUPPORT.md"                      '01_ARK_EXISTING_MED_BED_DESIGN\ark_decks\16_LIFE_SUPPORT.md'
Copy-File-Logged "$ark\08_STASIS_POD_DESIGN.md"                 '01_ARK_EXISTING_MED_BED_DESIGN\ark_decks\08_STASIS_POD_DESIGN.md'
Copy-File-Logged "$PHI\FUTURISTIC_DESIGN\PROOFS_VEHICLES\PHI_HEALING_DRONE_PROOF.md"            '01_ARK_EXISTING_MED_BED_DESIGN\devices\PHI_HEALING_DRONE_PROOF.md'
Copy-File-Logged "$PHI\FUTURISTIC_DESIGN\PROOFS_VEHICLES\PHI_AI_HEALING_DRONE_PROOF.md"         '01_ARK_EXISTING_MED_BED_DESIGN\devices\PHI_AI_HEALING_DRONE_PROOF.md'
Copy-File-Logged "$PHI\FUTURISTIC_DESIGN\PROOFS_VEHICLES\DEVICES\PHI_MEDICAL_STRETCHER_DRONE_PROOF.md" '01_ARK_EXISTING_MED_BED_DESIGN\devices\PHI_MEDICAL_STRETCHER_DRONE_PROOF.md'
Copy-File-Logged "$PHI\FUTURISTIC_DESIGN\PROOFS_VEHICLES\DEVICES\PHI_PHARMACY_DRONE_PROOF.md"   '01_ARK_EXISTING_MED_BED_DESIGN\devices\PHI_PHARMACY_DRONE_PROOF.md'
Copy-File-Logged "$PHI\FUTURISTIC_DESIGN\PROOFS_VEHICLES\DEVICES\PHI_SURGICAL_ASSIST_DRONE_PROOF.md" '01_ARK_EXISTING_MED_BED_DESIGN\devices\PHI_SURGICAL_ASSIST_DRONE_PROOF.md'
Copy-Dir-Logged  "$PHI\FUTURISTIC_DESIGN\PHI_AI_HEALING_DRONE"   '01_ARK_EXISTING_MED_BED_DESIGN\devices\PHI_AI_HEALING_DRONE' @('*.pyc') @('__pycache__')
Copy-File-Logged "$PHI\website\assets\listen\vehicle-doc\phi_healing_drone.mp3"     '01_ARK_EXISTING_MED_BED_DESIGN\audio\phi_healing_drone.mp3'
Copy-File-Logged "$PHI\website\assets\listen\vehicle-doc\phi_ai_healing_drone.mp3"  '01_ARK_EXISTING_MED_BED_DESIGN\audio\phi_ai_healing_drone.mp3'

# ============ 02_CORE_FREQUENCY_PROTOCOLS ============
foreach($f in @('09_FREQUENCY_PROTOCOLS.md','12_FREQUENCY_VERIFICATION.md','19_COMPLETE_COMPENDIUM.md','THE_GOLDEN_THREAD.md',
                '16_EVERYTHING_YOU_NEED_TO_KNOW.md','07_BRIDGE_ECONOMICS_MEDICINE.md','08_BRIDGE_MEDICINE_BIOLOGY.md',
                '05_BRIDGE_BIOLOGY_CHEMISTRY.md','PHI_DOMAINS_INDEX.md','00_UNIFIED_FIELD_THEORY.md')) {
    Copy-File-Logged "$PHI\$f" "02_CORE_FREQUENCY_PROTOCOLS\root_docs\$f"
}
foreach($f in @('frequency_protocols.py','frequency_experimenter.py','frequency_audio_generator.py','fruit_frequency_computer.py')) {
    Copy-File-Logged "$RES\$f" "02_CORE_FREQUENCY_PROTOCOLS\code\$f"
}
$langDir = "$PHI\laws"
foreach($f in @('047_biot_savart_law.md','1868_biot_savart_vortex_law.md','198_biological_field_law.md','2150_weber_fechner_bio.md',
                '249_beat_frequency.md','552_collision_frequency.md','736_plasma_frequency.md','740_cyclotron_frequency.md',
                '787_schumann_resonances.md','999_frequency_comb.md','1911_brunt_vaisala_frequency.md')) {
    Copy-File-Logged "$langDir\$f" "02_CORE_FREQUENCY_PROTOCOLS\physics_laws\$f"
}
Copy-File-Logged "$PHI\integration_audit\E6_frequencies_integration.md" '02_CORE_FREQUENCY_PROTOCOLS\integration\E6_frequencies_integration.md'
Copy-File-Logged "$PHI\EMERGING_LAWS_individual\LAW_2601_sumerian_frequency_ratios_phi_ladder.md" '02_CORE_FREQUENCY_PROTOCOLS\integration\LAW_2601_sumerian_frequency_ratios_phi_ladder.md'

# ============ 03_DICTIONARY_MEDICINE ============
Copy-Dir-Logged "$PHI\DICTIONARY\06_EXPANDED_MATHEMATICS\18_PHI_MEDICINE"             '03_DICTIONARY_MEDICINE\phi_medicine\18_PHI_MEDICINE'
Copy-Dir-Logged "$PHI\DICTIONARY\06_EXPANDED_MATHEMATICS\42_PHI_BIOLOGY"              '03_DICTIONARY_MEDICINE\phi_biology\42_PHI_BIOLOGY'
Copy-Dir-Logged "$PHI\DICTIONARY\06_EXPANDED_MATHEMATICS\43_PHI_NEUROSCIENCE"         '03_DICTIONARY_MEDICINE\phi_biology\43_PHI_NEUROSCIENCE'
Copy-Dir-Logged "$PHI\DICTIONARY\06_EXPANDED_MATHEMATICS\44_PHI_PSYCHOLOGY"           '03_DICTIONARY_MEDICINE\phi_biology\44_PHI_PSYCHOLOGY'
Copy-Dir-Logged "$PHI\DICTIONARY\06_EXPANDED_MATHEMATICS\75_PHI_ONCOLOGY"             '03_DICTIONARY_MEDICINE\phi_body_systems\75_PHI_ONCOLOGY'
Copy-Dir-Logged "$PHI\DICTIONARY\06_EXPANDED_MATHEMATICS\76_PHI_CARDIOLOGY"           '03_DICTIONARY_MEDICINE\phi_body_systems\76_PHI_CARDIOLOGY'
Copy-Dir-Logged "$PHI\DICTIONARY\06_EXPANDED_MATHEMATICS\77_PHI_ORTHOPEDICS"          '03_DICTIONARY_MEDICINE\phi_body_systems\77_PHI_ORTHOPEDICS'
Copy-Dir-Logged "$PHI\DICTIONARY\06_EXPANDED_MATHEMATICS\71_PHI_BIOTECHNOLOGY"        '03_DICTIONARY_MEDICINE\phi_body_systems\71_PHI_BIOTECHNOLOGY'
Copy-Dir-Logged "$PHI\DICTIONARY\06_EXPANDED_MATHEMATICS\48_PHI_MUSIC"                '03_DICTIONARY_MEDICINE\phi_sound_music\48_PHI_MUSIC'
Copy-Dir-Logged "$PHI\DICTIONARY\06_EXPANDED_MATHEMATICS\20_PHI_ACOUSTICS"            '03_DICTIONARY_MEDICINE\phi_sound_music\20_PHI_ACOUSTICS'
Copy-Dir-Logged "$PHI\DICTIONARY\02_APPLIED_MATHEMATICS\05_phi_engineering_biology"   '03_DICTIONARY_MEDICINE\applied\05_phi_engineering_biology'
Copy-File-Logged "$PHI\DICTIONARY\05_CS_TAXONOMY\08_SECURITY_SOCIETY\OVERVIEW.md"     '03_DICTIONARY_MEDICINE\cs_frequency_prescription\OVERVIEW.md'
Copy-File-Logged "$PHI\DICTIONARY\118_DEFINITIVE_FINAL_SUMMARY.md"                    '03_DICTIONARY_MEDICINE\118_DEFINITIVE_FINAL_SUMMARY.md'

# ============ 04_GENOME_DATA ============
Copy-File-Logged "$ANN\Other\G\GCF_000005845.2_ASM584v2_genomic.fna" '04_GENOME_DATA\nucleotide_genomes\GCF_000005845.2_ASM584v2_genomic.fna'
Copy-File-Logged "$PHI\feild-watch\sim\data\genome_NC_001678.fasta"  '04_GENOME_DATA\nucleotide_genomes\genome_NC_001678.fasta'
Copy-File-Logged "$ANN\Other\R\repaired_sequence.fa"                 '04_GENOME_DATA\nucleotide_genomes\repaired_sequence.fa'
Copy-Dir-Logged  "$RES\research_output\datasets"                     '04_GENOME_DATA\gene_expression\datasets' @('*.pyc') @('__pycache__')
# Re-downloadable platform annotations skipped (1.88 GB GPL6480/GPL570 family soft.gz + 35 MB GSE42507 GPL annots):
Remove-Item -LiteralPath "$MB\04_GENOME_DATA\gene_expression\datasets\GPL6480_family.soft.gz","$MB\04_GENOME_DATA\gene_expression\datasets\GPL570_family.soft.gz","$MB\04_GENOME_DATA\gene_expression\datasets\GSE42507\GPL6480.annot.txt","$MB\04_GENOME_DATA\gene_expression\datasets\GSE42507\GPL6480.annot.gz" -ErrorAction SilentlyContinue -Force
"SKIPPED-in-dest`t04_GENOME_DATA\gene_expression\datasets`tGPL6480_family.soft.gz + GPL570_family.soft.gz + GSE42507 GPL annots (platform annotations, re-downloadable)" | Add-Content -LiteralPath $LOG -Encoding utf8
foreach($d in @('sg14_brca','sg15_colorectal','sg16_cystic_fibrosis','sg17_sickle_cell')) {
    Copy-Dir-Logged "$RES\curative_design\$d\geo_data" "04_GENOME_DATA\geo_curative\$d\geo_data"
}
foreach($f in @('frequency_gene_analysis.py','frequency_gene_analysis_v2.py','frequency_gene_test_final.py','hme_frequency_analysis.py')) {
    Copy-File-Logged "$RES\research_output\$f" "04_GENOME_DATA\frequency_gene_mapping\$f"
}
Copy-File-Logged "$RES\3D_Printing_Ambient_Energy_Device\31_TOOTH_FREQUENCY_RESEARCH\05_MOUTH_SIMULATION\genome_harmonic_engineer.py"       '04_GENOME_DATA\phi_genome_simulations\genome_harmonic_engineer.py'
Copy-File-Logged "$RES\3D_Printing_Ambient_Energy_Device\31_TOOTH_FREQUENCY_RESEARCH\05_MOUTH_SIMULATION\genome_fold_resonance_test.py"      '04_GENOME_DATA\phi_genome_simulations\genome_fold_resonance_test.py'
Copy-File-Logged "$RES\3D_Printing_Ambient_Energy_Device\31_TOOTH_FREQUENCY_RESEARCH\05_MOUTH_SIMULATION\GENOME_FOLD_RESONANCE_RESULTS.md"   '04_GENOME_DATA\phi_genome_simulations\GENOME_FOLD_RESONANCE_RESULTS.md'
Copy-File-Logged "$RES\3D_Printing_Ambient_Energy_Device\31_TOOTH_FREQUENCY_RESEARCH\05_MOUTH_SIMULATION\genome_fold_resonance_results.json" '04_GENOME_DATA\phi_genome_simulations\genome_fold_resonance_results.json'
Copy-File-Logged "$PHI\feild-watch\sim\sim15_genome_phi.py"           '04_GENOME_DATA\phi_genome_simulations\sim15_genome_phi.py'
Copy-File-Logged "$PHI\feild-watch\sim\sim15b_genome_phi_ecoli.py"    '04_GENOME_DATA\phi_genome_simulations\sim15b_genome_phi_ecoli.py'
Copy-File-Logged "$PHI\feild-watch\sim\genome_phi_results.json"       '04_GENOME_DATA\phi_genome_simulations\genome_phi_results.json'
Copy-File-Logged "$RES\curative_design\batch_sg56_60_novel_genomes.py" '04_GENOME_DATA\phi_genome_simulations\batch_sg56_60_novel_genomes.py'
Copy-File-Logged "$RES\curative_design\sg13_genome_expansion\PLAN_10_CONDITIONS.md" '04_GENOME_DATA\phi_genome_simulations\PLAN_10_CONDITIONS.md'

# ============ 05_CURATIVE_DESIGN (whole tree minus .wav/.zip/pycache) ============
foreach($f in @('00_MEGA_PLAN.md','COMPLETE_ARCHITECTURE.md','GENE_HARMONIZATION_MASTER_KEY.md','RESEARCH_CONCLUSION.md','session-state.md','goal-decomposition.md',
                'validate_protocols.py','show_validation.py','run_validation.py','validation_results.json')) {
    Copy-File-Logged "$RES\curative_design\$f" "05_CURATIVE_DESIGN_PRECISION_MEDICINE\master\$f"
}
foreach($d in (Get-ChildItem "$RES\curative_design" -Directory | Where-Object { $_.Name -match '^sg' })) {
    Copy-Dir-Logged $d.FullName "05_CURATIVE_DESIGN_PRECISION_MEDICINE\per_disease\$($d.Name)" @('*.wav','*.zip','*.pyc') @('__pycache__')
}

# ============ 06_TOOTH_FREQUENCY_RESEARCH ============
$tooth = "$RES\3D_Printing_Ambient_Energy_Device\31_TOOTH_FREQUENCY_RESEARCH"
foreach($f in @('README.md','MASTER_TOOTH_HEALING_PROTOCOL.md','MASTER_FIRE_OUT_AND_GROW_PROTOCOL.md','INFECTION_REMOVAL_DEFINITIVE_VERDICT.md','FIRE_TOOLKIT.md')) {
    Copy-File-Logged "$tooth\$f" "06_TOOTH_FREQUENCY_RESEARCH\root_docs\$f"
}
Copy-Dir-Logged "$tooth\01_LOCAL_RESEARCH_INVENTORY"  '06_TOOTH_FREQUENCY_RESEARCH\01_local_inventory'
Copy-Dir-Logged "$tooth\02_LOCAL_DATASETS"            '06_TOOTH_FREQUENCY_RESEARCH\02_local_datasets'
Copy-Dir-Logged "$tooth\03_OPEN_SOURCE_DATASETS"      '06_TOOTH_FREQUENCY_RESEARCH\03_open_source_datasets'
Copy-Dir-Logged "$tooth\04_LITERATURE_VALIDATED"      '06_TOOTH_FREQUENCY_RESEARCH\04_literature_validated' @('*.pyc') @('__pycache__')
Copy-Dir-Logged "$tooth\05_MOUTH_SIMULATION"          '06_TOOTH_FREQUENCY_RESEARCH\05_mouth_simulation' @('*.wav','*.pyc') @('__pycache__')
Copy-Dir-Logged "$tooth\06_META_SYNTHESIS"            '06_TOOTH_FREQUENCY_RESEARCH\06_meta_synthesis' @('*.pyc') @('__pycache__')
Copy-Dir-Logged "$tooth\07_REGROWTH"                  '06_TOOTH_FREQUENCY_RESEARCH\07_regrowth'
Copy-Dir-Logged "$tooth\08_PLAGUE_FREQUENCY_RESEARCH" '06_TOOTH_FREQUENCY_RESEARCH\08_plague_frequency_research' @('*.wav','*.pyc') @('__pycache__')

# ============ 07_ANNIKA_ARCHIVE_SALVAGE ============
$annCode="$ANN\Code"
Copy-File-Logged "$annCode\U\universal_frequency_scanner.py"        '07_ANNIKA_ARCHIVE_SALVAGE\scanners\universal_frequency_scanner.py'
Copy-File-Logged "$annCode\U\universal_frequency_scanner-1.py"      '07_ANNIKA_ARCHIVE_SALVAGE\scanners\universal_frequency_scanner-1.py'
Copy-File-Logged "$annCode\P\pure_software_frequency_scanner.py"    '07_ANNIKA_ARCHIVE_SALVAGE\scanners\pure_software_frequency_scanner.py'
Copy-File-Logged "$annCode\F\frequency_scan.py"                     '07_ANNIKA_ARCHIVE_SALVAGE\scanners\frequency_scan.py'
Copy-File-Logged "$annCode\F\frequency_scan (1).py"                 '07_ANNIKA_ARCHIVE_SALVAGE\scanners\frequency_scan_(1).py'
Copy-File-Logged "$annCode\F\frequency_scan_no_args.py"             '07_ANNIKA_ARCHIVE_SALVAGE\scanners\frequency_scan_no_args.py'
Copy-File-Logged "$annCode\F\frequency-test.py"                     '07_ANNIKA_ARCHIVE_SALVAGE\scanners\frequency-test.py'
Copy-File-Logged "$annCode\F\frequency-AI.py"                       '07_ANNIKA_ARCHIVE_SALVAGE\scanners\frequency-AI.py'
Copy-File-Logged "$annCode\C\consciousness_frequency_translator.py" '07_ANNIKA_ARCHIVE_SALVAGE\scanners\consciousness_frequency_translator.py'
Copy-File-Logged "$annCode\T\trainheal.py"                          '07_ANNIKA_ARCHIVE_SALVAGE\scanners\trainheal.py'
Copy-Dir-Logged "$ANN\Documents\F" '07_ANNIKA_ARCHIVE_SALVAGE\scan_records' 
# only the frequency_scan_*.txt get kept from that copy:
Get-ChildItem "$MB\07_ANNIKA_ARCHIVE_SALVAGE\scan_records" -File | Where-Object { $_.Name -notmatch '^frequency_scan_' } | Remove-Item -Force -ErrorAction SilentlyContinue
Copy-File-Logged "$ANN\Documents\H\healing_device_math.json"        '07_ANNIKA_ARCHIVE_SALVAGE\device_data\healing_device_math.json'
Copy-File-Logged "$ANN\Documents\B\blind_frequency_sweep_results.json" '07_ANNIKA_ARCHIVE_SALVAGE\device_data\blind_frequency_sweep_results.json'
Copy-File-Logged "$ANN\Spreadsheets\H\sort\hfnlb_crystal_drive_frequencies.csv" '07_ANNIKA_ARCHIVE_SALVAGE\device_data\hfnlb_crystal_drive_frequencies.csv'
Copy-File-Logged "$ANN\Spreadsheets\H\sort\hfnlb_crystal_spectrum_comparison.csv" '07_ANNIKA_ARCHIVE_SALVAGE\device_data\hfnlb_crystal_spectrum_comparison.csv'

# ============ 08_ANCIENT_FREQUENCY_RESEARCH ============
Copy-Dir-Logged "$PHI\01_ANCIENT_RESEARCH\03_CIVILIZATIONS" '08_ANCIENT_FREQUENCY_RESEARCH\civilizations'
Copy-Dir-Logged "$PHI\01_ANCIENT_RESEARCH\06_SYNTHESIS"     '08_ANCIENT_FREQUENCY_RESEARCH\synthesis'
Copy-Dir-Logged "$PHI\01_ANCIENT_RESEARCH\08_CODE"          '08_ANCIENT_FREQUENCY_RESEARCH\code'
Copy-File-Logged "$RES\research_output\ancient_frequency_protocols\Healing_Protocols\healing_protocols_compilation.md" '08_ANCIENT_FREQUENCY_RESEARCH\healing_protocols_compilation.md\healing_protocols_compilation.md'

# ============ 09_BIOGENIC_HEALING_FIELD ============
Copy-File-Logged 'C:\Users\delta\brain\v6\production\biogenic_healing_module.py' '09_BIOGENIC_HEALING_FIELD\production\biogenic_healing_module.py'
Copy-File-Logged 'C:\Users\delta\brain\v6\tests\test_biogenic_healing_protocol.py' '09_BIOGENIC_HEALING_FIELD\tests\test_biogenic_healing_protocol.py'
foreach($f in (Get-ChildItem 'C:\Users\delta\brain\v6\results' -File | Where-Object { $_.Name -match 'biogenic_healing_protocol_test_results' })) {
    Copy-File-Logged $f.FullName "09_BIOGENIC_HEALING_FIELD\results\$($f.Name)"
}

# ============ 10_AGENT_HEALING_PROTOCOLS ============
$gaia = "$RES\AGENTS\gaia-unity"
Copy-File-Logged "$gaia\protocols\healing_protocol.py" '10_AGENT_HEALING_PROTOCOLS\gaia_unity\healing_protocol.py'
Copy-File-Logged "$gaia\healing_transmission.py"       '10_AGENT_HEALING_PROTOCOLS\gaia_unity\healing_transmission.py'
Copy-File-Logged "$gaia\tests\test_protocols\test_healing_protocol.py" '10_AGENT_HEALING_PROTOCOLS\gaia_unity\test_healing_protocol.py'
Copy-File-Logged "$gaia\docs\superpowers\plans\2026-06-27-healing-frequency-propagation.md" '10_AGENT_HEALING_PROTOCOLS\gaia_unity\2026-06-27-healing-frequency-propagation.md'

# ============ 11_TESTING_RESULTS ============
Copy-Dir-Logged "$RES\20_SPECIALIZED_DIRECTORIES\FREQUENCY_TESTING_RESULTS"            '11_TESTING_RESULTS\FREQUENCY_TESTING_RESULTS' @('*.pyc') @('__pycache__')
Copy-Dir-Logged "$RES\20_SPECIALIZED_DIRECTORIES\FREQUENCY_ANALYSIS_RESULTS"           '11_TESTING_RESULTS\FREQUENCY_ANALYSIS_RESULTS'
Copy-Dir-Logged "$RES\20_SPECIALIZED_DIRECTORIES\FREQUENCY_ENERGY_COLLECTION_RESULTS"  '11_TESTING_RESULTS\FREQUENCY_ENERGY_COLLECTION_RESULTS'
Copy-Dir-Logged "$RES\20_SPECIALIZED_DIRECTORIES\GOLDEN_AGE_WATER_TEST_RESULTS"        '11_TESTING_RESULTS\GOLDEN_AGE_WATER_TEST_RESULTS'
Copy-Dir-Logged "$RES\20_SPECIALIZED_DIRECTORIES\MUSCLE_NOURISHMENT_PROTOCOLS_V4"      '11_TESTING_RESULTS\MUSCLE_NOURISHMENT_PROTOCOLS_V4'
Copy-Dir-Logged "$RES\20_SPECIALIZED_DIRECTORIES\MUSCLE_NOURISHMENT_PROTOCOLS_V5"      '11_TESTING_RESULTS\MUSCLE_NOURISHMENT_PROTOCOLS_V5'
Copy-Dir-Logged "$RES\20_SPECIALIZED_DIRECTORIES\EMF_1000PERSON_SURVEY"                '11_TESTING_RESULTS\EMF_1000PERSON_SURVEY'
Copy-Dir-Logged "$RES\20_SPECIALIZED_DIRECTORIES\CELL_MUSCLE_ENHANCEMENT_RESULTS"      '11_TESTING_RESULTS\CELL_MUSCLE_ENHANCEMENT_RESULTS'
Copy-Dir-Logged "$RES\20_SPECIALIZED_DIRECTORIES\SGAMP_SQUID_AXON"                     '11_TESTING_RESULTS\SGAMP_SQUID_AXON' @('*.pyc') @('__pycache__')
Copy-Dir-Logged "$RES\20_SPECIALIZED_DIRECTORIES\BBBC021_CELL_MORPHOLOGY"              '11_TESTING_RESULTS\BBBC021_CELL_MORPHOLOGY' @('*.pyc') @('__pycache__')

# ============ 12_AUDIO_ASSETS ============
Copy-Dir-Logged "$RES\frequency_audio" '12_AUDIO_ASSETS\frequency_audio'

# ============ 13_IMMORTALITY_REGISTER ============
foreach($f in (Get-ChildItem "$PHI\IMMORTALITY_REGISTER" -File)) { Copy-File-Logged $f.FullName "13_IMMORTALITY_REGISTER\$($f.Name)" }

# ============ 14_EM_FIELD_DEVICE_PHYSICS ============
Copy-Dir-Logged "$PHI\em-feild" '14_EM_FIELD_DEVICE_PHYSICS\em_feild' @('*.pyc') @('__pycache__')

# ============ 15_FREQUENCY_REVOLUTIONS ============
Copy-Dir-Logged "$RES\15_FREQUENCY_REVOLUTIONS" '15_FREQUENCY_REVOLUTIONS' @('*.pyc') @('__pycache__')

"manifest lines: $((Get-Content $LOG).Count-1)"
"done."
