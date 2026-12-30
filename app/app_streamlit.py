import streamlit as st
import requests
import json
import os
from PIL import Image

st.set_page_config(
    page_title="Nexus CarClaim AI — Plateforme de Triage Multimodal",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .main { background-color: #f8fafc; }
    .badge-standard {
        background-color: #dcfce7;
        color: #15803d;
        padding: 8px 18px;
        border-radius: 9999px;
        font-weight: 700;
        font-size: 1.1rem;
        display: inline-block;
        border: 1px solid #86efac;
    }
    .badge-human {
        background-color: #fef3c7;
        color: #b45309;
        padding: 8px 18px;
        border-radius: 9999px;
        font-weight: 700;
        font-size: 1.1rem;
        display: inline-block;
        border: 1px solid #fcd34d;
    }
    .badge-expert {
        background-color: #fee2e2;
        color: #b91c1c;
        padding: 8px 18px;
        border-radius: 9999px;
        font-weight: 700;
        font-size: 1.1rem;
        display: inline-block;
        border: 1px solid #fca5a5;
    }
    .cov-probable {
        background-color: #ecfdf5;
        color: #065f46;
        padding: 6px 14px;
        border-radius: 8px;
        font-weight: 700;
        border: 1px solid #a7f3d0;
    }
    .cov-exclusion {
        background-color: #fffbeb;
        color: #92400e;
        padding: 6px 14px;
        border-radius: 8px;
        font-weight: 700;
        border: 1px solid #fde68a;
    }
    .cov-noncouvert {
        background-color: #fef2f2;
        color: #991b1b;
        padding: 6px 14px;
        border-radius: 8px;
        font-weight: 700;
        border: 1px solid #fecaca;
    }
    .cov-nondet {
        background-color: #f1f5f9;
        color: #475569;
        padding: 6px 14px;
        border-radius: 8px;
        font-weight: 700;
        border: 1px solid #cbd5e1;
    }
    .diag-box {
        background-color: #ffffff;
        border-left: 4px solid #0284c7;
        padding: 16px 20px;
        border-radius: 8px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.06);
        margin-bottom: 14px;
    }
    .citation-card {
        background-color: #f8fafc;
        border-left: 3px solid #10b981;
        padding: 10px 14px;
        border-radius: 4px;
        margin-bottom: 8px;
        font-size: 0.92rem;
    }
</style>
""", unsafe_allow_html=True)

LOGO_PATH = "logo nexus.png"

with st.sidebar:
    if os.path.exists(LOGO_PATH):
        st.image(LOGO_PATH, use_container_width=True)
    else:
        st.markdown("### 🏢 **NEXUS INSURANCE AI**")
    
    st.markdown("### Configuration du Système")
    target_mode = st.radio("Cible d'orchestration :", ["API Directe", "Webhook n8n"])
    
    if target_mode == "API Directe":
        default_url = "http://localhost:5000/claim"
    else:
        n8n_test = st.checkbox("Mode Test (/webhook-test/)", value=False)
        default_url = "http://localhost:5678/webhook-test/carclaim" if n8n_test else "http://localhost:5678/webhook/carclaim"

    api_url = st.text_input("URL du point d'entrée :", value=default_url)
    formule_choice = st.selectbox("Formule de Souscription :", ["confort", "eco", "tous_risques", "tiers"], index=0)

    if st.button("Vérifier connectivité"):
        try:
            health_url = api_url.replace("/claim", "/health") if "/claim" in api_url else api_url
            r = requests.get(health_url, timeout=5)
            if r.status_code == 200:
                hdata = r.json() if r.headers.get("content-type", "").startswith("application/json") else {}
                st.success(f"Connexion établie avec succès. (RAG Schema: {hdata.get('schema_version', 'v2')})")
            elif r.status_code == 404 and "webhook" in api_url:
                st.warning("n8n actif mais webhook non prêt. Cliquez sur 'Publish' ou 'Listen for test event'.")
            else:
                st.warning(f"Réponse code {r.status_code}")
        except Exception as e:
            st.error(f"Injoignable : {e}")

col_logo, col_title = st.columns([1, 4])
with col_logo:
    if os.path.exists(LOGO_PATH):
        st.image(LOGO_PATH, width=170)
with col_title:
    st.title("Nexus CarClaim AI — Triage Intelligent de Sinistres")
    st.caption("Plateforme d'aide à la décision basée sur un écosystème multi-agents : vision par ordinateur, extraction de documents et analyse juridique RAG augmentée par LLM.")

st.markdown("---")

col_in1, col_in2 = st.columns([1, 1])

with col_in1:
    st.subheader("1. Constat Amiable (Obligatoire)")
    constat_file = st.file_uploader("Document du constat (PDF, PNG, JPG)", type=["pdf", "png", "jpg", "jpeg"])
    
    if constat_file:
        if constat_file.type == "application/pdf":
            st.info(f"Fichier PDF chargé : {constat_file.name} ({round(constat_file.size/1024, 1)} Ko)")
        else:
            img = Image.open(constat_file)
            st.image(img, caption="Aperçu du constat", use_container_width=True)

with col_in2:
    st.subheader("2. Photos du Véhicule (1 à 3)")
    photo_files = st.file_uploader("Photos des dommages (PNG, JPG)", type=["png", "jpg", "jpeg"], accept_multiple_files=True)
    
    if photo_files:
        photo_cols = st.columns(min(len(photo_files), 3))
        for idx, pf in enumerate(photo_files[:3]):
            with photo_cols[idx]:
                p_img = Image.open(pf)
                st.image(p_img, caption=f"Photo {idx+1}", use_container_width=True)

st.subheader("3. Déclaration Complémentaire de l'Assuré")
description = st.text_area("Observations libres :", placeholder="Ex : Collision à un carrefour avec tiers, choc à l'arrière, aucun dommage corporel constaté.", height=80)

btn_analyze = st.button("🚀 Lancer l'Analyse du Dossier", type="primary", use_container_width=True)

if btn_analyze:
    if not constat_file:
        st.error("Veuillez charger au moins le constat amiable avant de lancer l'analyse.")
    else:
        with st.spinner("Analyse multimodale Nexus en cours (Vision, Document, RAG V2, Diagnostic LLM)..."):
            try:
                files = [("file", (constat_file.name, constat_file.getvalue(), constat_file.type))]
                if photo_files:
                    for idx, pf in enumerate(photo_files[:3]):
                        files.append(("photos", (pf.name, pf.getvalue(), pf.type)))
                        files.append((f"photo{idx+1}", (pf.name, pf.getvalue(), pf.type)))

                data = {
                    "description": description,
                    "formule": formule_choice
                }
                resp = requests.post(api_url, files=files, data=data, timeout=180)
                
                if resp.status_code == 200:
                    res = resp.json()
                    st.session_state["last_result"] = res
                    st.success("Analyse terminée avec succès.")
                else:
                    st.error(f"Erreur API ({resp.status_code}) : {resp.text}")
            except Exception as ex:
                st.error(f"Échec de la communication avec le service : {ex}")

if "last_result" in st.session_state:
    res = st.session_state["last_result"]
    syn = res.get("synthesis", {})
    routing = syn.get("routing", res.get("routage", "human_review"))
    routing_lbl = syn.get("routing_label", res.get("routage_libelle", routing))
    conf = syn.get("confidence_indicative", res.get("confiance_indicative", 0.0))
    reasons = syn.get("reasons", res.get("motifs", []))
    explanation = syn.get("explanation", res.get("explication", ""))
    cross_issues = syn.get("cross_check_issues", res.get("incoherences_detectees", []))
    diag = res.get("llm_diagnosis", {})
    rag = res.get("rag", {})
    cov = rag.get("coverage", res.get("rag_v2", {}))

    st.markdown("---")
    st.header(f"Résultat du Pré-triage — Dossier {res.get('claim_id')}")

    kpi1, kpi2, kpi3 = st.columns([1.5, 1, 1])
    with kpi1:
        if routing == "standard_processing":
            st.markdown(f'<div class="badge-standard">✅ {routing_lbl}</div>', unsafe_allow_html=True)
        elif routing == "expert_review":
            st.markdown(f'<div class="badge-expert">🚨 {routing_lbl}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="badge-human">⚠️ {routing_lbl}</div>', unsafe_allow_html=True)
    with kpi2:
        st.metric("Confiance Globale", f"{int(conf * 100)}%" if conf else "N/A")
    with kpi3:
        st.metric("Temps de Traitement", f"{res.get('seconds', res.get('duree_traitement_secondes', 0))} s")

    if cross_issues:
        for ci in cross_issues:
            st.warning(f"⚠️ **Incohérence Détectée :** {ci}")

    st.markdown("#### Motifs de la décision :")
    for r in reasons:
        st.markdown(f"- {r}")

    if explanation:
        st.info(f"💡 **Synthèse Explicative du RAG & Diagnostic :** {explanation}")

    tab_vis, tab_doc, tab_rag, tab_qa, tab_json = st.tabs([
        "🔍 Agent Vision", 
        "📄 Agent Document", 
        "⚖️ Agent RAG V2 (Couverture & Citations)",
        "💬 Assistant Juridique QA",
        "⚙️ Trace & JSON Brut"
    ])

    with tab_vis:
        vis = res.get("vision", {})
        st.subheader("Analyse Visuelle des Dommages (YOLOv8 + Qwen-VL)")
        st_val = vis.get("status", vis.get("statut"))
        if st_val == "ok":
            v_col1, v_col2, v_col3 = st.columns(3)
            v_col1.metric("Zone Principale", vis.get("damage_area", vis.get("zone_dommage", "-")))
            v_col2.metric("Type de Dommage", vis.get("damage_type", vis.get("type_dommage", "-")))
            v_col3.metric("Sévérité Estimée", str(vis.get("severity", vis.get("gravite", "-"))).upper())
            
            st.markdown(f"**Indice Visuel :** {vis.get('evidence', vis.get('indices', 'N/A'))}")
            st.markdown(f"**Confiance du Détecteur :** {int(float(vis.get('confidence', vis.get('confiance', 0.85)))*100)}%")

            damages = vis.get("damages", vis.get("dommages_confirmes", []))
            if damages:
                st.markdown("##### Détail des détections :")
                st.dataframe(damages)
        else:
            st.write(f"Statut vision : {st_val or 'Non analysé'}")

    with tab_doc:
        doc = res.get("document", {})
        facts = doc.get("output") or doc.get("facts") or res.get("constat", {})
        st.subheader("Faits Extraits du Constat (Donut OCR + Gemini)")
        
        st.markdown(f"**Moyen d'extraction :** {doc.get('source', doc.get('source_lecture', '-'))} (Score : {doc.get('score', doc.get('score_lecture', '-'))})")
        if doc.get("needs_review") or doc.get("a_revoir"):
            st.warning("⚠️ L'agent Document signale que la lecture nécessite une validation humaine.")

        d_col1, d_col2 = st.columns(2)
        with d_col1:
            st.markdown(f"- **Date de l'accident :** {facts.get('accident_date', facts.get('date', '-'))}")
            st.markdown(f"- **Heure :** {facts.get('accident_time', facts.get('heure', '-'))}")
            st.markdown(f"- **Type de collision :** {facts.get('accident_type', facts.get('type', '-'))}")
            st.markdown(f"- **Blessés déclarés :** {facts.get('injuries_reported', facts.get('blesses', '-'))}")
        with d_col2:
            st.markdown(f"- **Dommages à un tiers :** {facts.get('third_party_damage', '-')}")
            st.markdown(f"- **Observations :** {facts.get('observations', '-')}")

        parties = facts.get("parties", {})
        if parties or facts.get("conducteur_A"):
            st.markdown("##### Véhicules Impliqués :")
            p_col1, p_col2 = st.columns(2)
            with p_col1:
                st.markdown("**Véhicule A (Assuré) :**")
                va = parties.get("A", {})
                st.markdown(f"- Conducteur : {va.get('driver_name', facts.get('conducteur_A', '-'))}")
                st.markdown(f"- Plaque : {va.get('plate', facts.get('plaque_A', '-'))}")
                st.markdown(f"- Dommages déclarés : {va.get('apparent_damage', facts.get('dommage_A', '-'))}")
            with p_col2:
                st.markdown("**Véhicule B (Tiers) :**")
                vb = parties.get("B", {})
                st.markdown(f"- Conducteur : {vb.get('driver_name', facts.get('conducteur_B', '-'))}")
                st.markdown(f"- Plaque : {vb.get('plate', facts.get('plaque_B', '-'))}")
                st.markdown(f"- Dommages déclarés : {vb.get('apparent_damage', facts.get('dommage_B', '-'))}")

    with tab_rag:
        st.subheader("Analyse de Couverture Contractuelle — Agent RAG V2")
        
        statut_cov = cov.get("statut", cov.get("statut_couverture", "couvert_probable"))
        col_c1, col_c2 = st.columns([1, 2])
        with col_c1:
            if statut_cov == "couvert_probable":
                st.markdown('<div class="cov-probable">✔ Couverture Probable</div>', unsafe_allow_html=True)
            elif statut_cov == "exclusion_possible":
                st.markdown('<div class="cov-exclusion">⚠ Exclusion Possible</div>', unsafe_allow_html=True)
            elif statut_cov == "non_couvert_formule":
                st.markdown('<div class="cov-noncouvert">✖ Non Couvert par la Formule</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="cov-nondet">❓ Non Déterminable</div>', unsafe_allow_html=True)
            st.markdown(f"**Garantie identifiée :** {cov.get('garantie', cov.get('garantie_identifiee', cov.get('garantie_retenue', 'N/A')))}")
            st.markdown(f"**Confiance RAG :** {str(cov.get('confiance', cov.get('confiance_rag', 'moyenne'))).upper()}")
        
        with col_c2:
            st.markdown(f"**Justification Juridique :**\n{cov.get('justification', '-')}")
            excl = cov.get("exclusions_a_verifier", [])
            if excl:
                st.markdown(f"**Points de vigilance / Exclusions potentielles :** {', '.join(excl)}")

        citations = rag.get("citations", res.get("rag_v2", {}).get("citations_certifiees", []))
        if citations:
            st.markdown("##### 📜 Citations Certifiées (Vérification Anti-Hallucination Déterministe)")
            for cit in citations:
                st.markdown(f"""
                <div class="citation-card">
                    <b>Article {cit.get('article_id', 'N/A')}</b> (Formule: {cit.get('formule', 'commun')}) :<br/>
                    <i>« {cit.get('extrait', '')} »</i>
                </div>
                """, unsafe_allow_html=True)

        if diag:
            st.markdown("---")
            st.subheader("Diagnostic Approfondi LLM")
            if diag.get("garanties_mobilisables"):
                st.markdown("**Garanties Mobilisables :**")
                for g in diag.get("garanties_mobilisables", []):
                    st.markdown(f"- {g}")
            if diag.get("analyse_exclusions"):
                st.markdown(f"**Analyse Exclusions / Franchises :** {diag.get('analyse_exclusions')}")
            if diag.get("controle_coherence"):
                st.markdown(f"**Contrôle de Cohérence :** {diag.get('controle_coherence')}")

        st.markdown("---")
        st.subheader("Clauses Contractuelles Retrouvées par RRF")
        passages = rag.get("passages", res.get("clauses_contrat", []))
        if passages:
            for p in passages:
                with st.expander(f"Article {p.get('article_id', p.get('article'))} — {p.get('clause_title', p.get('titre'))} (Score: {p.get('rrf_score', p.get('score'))})"):
                    st.write(p.get("text", p.get("extrait", "")))
        else:
            st.info("Aucune clause spécifique n'a dépassé le seuil de pertinence.")

    with tab_qa:
        st.subheader("Assistant Juridique Interactif (Q&A sur Contrat & Sinistre)")
        st.markdown("Posez toute question relative à ce sinistre ou aux conditions générales du contrat d'assurance. Le LLM répondra sur la base des faits établis et des clauses certifiées.")
        
        user_q = st.text_input("Votre question :", placeholder="Ex : Dans quel délai dois-je faire parvenir le constat ? Ou quelle franchise s'applique ?")
        if st.button("Obtenir une réponse certifiée"):
            if user_q:
                with st.spinner("Recherche et génération certifiée par LLM..."):
                    try:
                        if target_mode == "Webhook n8n":
                            qa_url = api_url
                            qa_payload = {
                                "question": user_q,
                                "claim_context": {
                                    "facts": facts,
                                    "vision": vis,
                                    "claim_id": res.get("claim_id")
                                }
                            }
                        else:
                            qa_url = api_url.replace("/claim", "/qa") if "/claim" in api_url else "http://localhost:5000/qa"
                            qa_payload = {
                                "question": user_q,
                                "claim_context": {
                                    "facts": facts,
                                    "vision": vis,
                                    "claim_id": res.get("claim_id")
                                }
                            }
                        qa_resp = requests.post(qa_url, json=qa_payload, timeout=30)
                        if qa_resp.status_code == 200:
                            q_json = qa_resp.json()
                            ans_txt = q_json.get("answer", q_json.get("explication", "Réponse générée avec succès."))
                            st.markdown(f'<div class="diag-box"><b>Réponse de l\'Assistant Nexus :</b><br/>{ans_txt}</div>', unsafe_allow_html=True)
                        else:
                            st.error(f"Erreur QA ({qa_resp.status_code}) : {qa_resp.text}")
                    except Exception as err:
                        st.error(f"Impossible de joindre le service QA : {err}")

    with tab_json:
        st.subheader("Traçabilité d'Exécution")
        st.dataframe(res.get("trace", []))
        st.subheader("JSON Brut")
        st.json(res)
