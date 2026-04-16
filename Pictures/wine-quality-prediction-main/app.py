import streamlit as st
import pandas as pd
import pickle
import os
import plotly.express as px
import plotly.graph_objects as go

# Configuration de la page
st.set_page_config(
    page_title="Prédiction Qualité du Vin",
    page_icon="🍷",
    layout="wide"
)

# Titre principal
st.title("🍷 Prédiction de la Qualité du Vin")
st.markdown("---")

# Chargement des modèles
@st.cache_resource
def load_models():
    pipe_red_path = os.path.join("Pipeline vin rouge", "pipeline_multiple.mod")
    pipe_white_path = os.path.join("Pipeline vin blanc", "pipeline_polynomiale.mod")
    
    pipe_red = pickle.load(open(pipe_red_path, "rb"))
    pipe_white = pickle.load(open(pipe_white_path, "rb"))
    
    return pipe_red, pipe_white

try:
    pipe_red, pipe_white = load_models()
    st.success("✅ Modèles chargés avec succès!")
except Exception as e:
    st.error(f"❌ Erreur de chargement des modèles: {e}")
    st.stop()

# Sidebar pour la navigation
st.sidebar.title("Navigation")
page = st.sidebar.radio(
    "Choisissez votre mode de prédiction",
    ["🎯 Prédiction Manuelle", "📁 Upload CSV", "📊 Comparaison"]
)

# Définition des caractéristiques du vin
def get_wine_features(wine_type):
    features = {
        'fixed acidity': st.number_input("Acidité Fixe", min_value=0.0, max_value=20.0, value=7.4, step=0.1),
        'volatile acidity': st.number_input("Acidité Volatile", min_value=0.0, max_value=2.0, value=0.7, step=0.01),
        'citric acid': st.number_input("Acide Citrique", min_value=0.0, max_value=1.0, value=0.0, step=0.01),
        'residual sugar': st.number_input("Sucre Résiduel", min_value=0.0, max_value=50.0, value=1.9, step=0.1),
        'chlorides': st.number_input("Chlorures", min_value=0.0, max_value=1.0, value=0.076, step=0.001),
        'free sulfur dioxide': st.number_input("Dioxyde de Soufre Libre", min_value=0, max_value=300, value=11, step=1),
        'total sulfur dioxide': st.number_input("Dioxyde de Soufre Total", min_value=0, max_value=400, value=34, step=1),
        'density': st.number_input("Densité", min_value=0.98, max_value=1.04, value=0.9978, step=0.0001, format="%.4f"),
        'pH': st.number_input("pH", min_value=2.0, max_value=5.0, value=3.51, step=0.01),
        'sulphates': st.number_input("Sulfates", min_value=0.0, max_value=2.0, value=0.56, step=0.01),
        'alcohol': st.number_input("Alcool (% vol)", min_value=8.0, max_value=15.0, value=9.4, step=0.1)
    }
    return features

def predict_quality(features, wine_type):
    df = pd.DataFrame([features])
    
    if wine_type == "Rouge":
        prediction = pipe_red.predict(df)[0]
        probability = pipe_red.predict_proba(df)[0][1]
    else:
        prediction = pipe_white.predict(df)[0]
        probability = pipe_white.predict_proba(df)[0][1]
    
    return prediction, probability

# Page 1: Prédiction Manuelle
if page == "🎯 Prédiction Manuelle":
    st.header("🎯 Prédiction Personnalisée")
    
    col1, col2 = st.columns(2)
    
    with col1:
        wine_type = st.radio(
            "Type de Vin",
            ["Rouge", "Blanc"],
            horizontal=True
        )
        
        if wine_type == "Rouge":
            st.markdown("### 🔴 Vin Rouge")
        else:
            st.markdown("### ⚪ Vin Blanc")
    
    with col2:
        st.markdown("### 📊 Guide des Valeurs Typiques")
        st.info(
            "**Vin Rouge:** Alcool 9-12%, pH 3.2-3.6, Densité 0.99-1.00\n\n"
            "**Vin Blanc:** Alcool 9-14%, pH 2.9-3.4, Densité 0.99-1.01"
        )
    
    st.markdown("---")
    
    # Collecte des caractéristiques
    features = get_wine_features(wine_type)
    
    # Bouton de prédiction
    if st.button("🔮 Prédire la Qualité", type="primary", use_container_width=True):
        with st.spinner("Analyse en cours..."):
            prediction, probability = predict_quality(features, wine_type)
        
        # Affichage des résultats
        st.markdown("---")
        st.subheader("📋 Résultats de la Prédiction")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if prediction == 1:
                st.success("### 🍷 BON VIN")
                st.balloons()
            else:
                st.error("### ❌ MAUVAIS VIN")
        
        with col2:
            st.metric("Probabilité d'être un bon vin", f"{probability:.1%}")
        
        with col3:
            confidence = probability if prediction == 1 else 1 - probability
            st.metric("Niveau de Confiance", f"{confidence:.1%}")
        
        # Jauge de probabilité
        fig = go.Figure(go.Indicator(
            mode = "gauge+number",
            value = probability * 100,
            title = {'text': "Probabilité Bon Vin (%)"},
            domain = {'x': [0, 1], 'y': [0, 1]},
            gauge = {
                'axis': {'range': [None, 100]},
                'bar': {'color': "darkred"},
                'steps': [
                    {'range': [0, 33], 'color': "lightgray"},
                    {'range': [33, 66], 'color': "gray"},
                    {'range': [66, 100], 'color': "darkgreen"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 70
                }
            }
        ))
        fig.update_layout(height=300)
        st.plotly_chart(fig, use_container_width=True)
        
        # Détails des caractéristiques
        with st.expander("🔍 Voir les détails des caractéristiques"):
            st.json(features)
            
            # Analyse des caractéristiques clés
            st.markdown("#### 📈 Analyse des caractéristiques")
            col1, col2 = st.columns(2)
            
            with col1:
                if features['alcohol'] > 11:
                    st.success(f"✅ Bon niveau d'alcool: {features['alcohol']}%")
                else:
                    st.warning(f"⚠️ Alcool un peu bas: {features['alcohol']}%")
                
                if 3.0 <= features['pH'] <= 3.6:
                    st.success(f"✅ pH équilibré: {features['pH']}")
                else:
                    st.warning(f"⚠️ pH à surveiller: {features['pH']}")
            
            with col2:
                if features['volatile acidity'] < 0.5:
                    st.success(f"✅ Bonne acidité volatile: {features['volatile acidity']}")
                else:
                    st.warning(f"⚠️ Acidité volatile élevée: {features['volatile acidity']}")

# Page 2: Upload CSV
elif page == "📁 Upload CSV":
    st.header("📁 Prédiction par Lot (CSV)")
    
    wine_type = st.radio("Type de Vin pour le CSV", ["Rouge", "Blanc"], horizontal=True)
    
    st.markdown("""
    ### Format du fichier CSV
    Votre fichier doit contenir les colonnes suivantes:
    - fixed acidity, volatile acidity, citric acid, residual sugar, chlorides
    - free sulfur dioxide, total sulfur dioxide, density, pH, sulphates, alcohol
    """)
    
    uploaded_file = st.file_uploader("Choisissez un fichier CSV", type="csv")
    
    if uploaded_file is not None:
        try:
            df = pd.read_csv(uploaded_file)
            st.write("### Aperçu des données:", df.head())
            
            if st.button("🚀 Lancer la Prédiction", type="primary"):
                with st.spinner("Prédiction en cours..."):
                    if wine_type == "Rouge":
                        predictions = pipe_red.predict(df)
                        probabilities = pipe_red.predict_proba(df)[:, 1]
                    else:
                        predictions = pipe_white.predict(df)
                        probabilities = pipe_white.predict_proba(df)[:, 1]
                
                # Ajout des résultats
                df['Prédiction'] = ["Bon" if p == 1 else "Mauvais" for p in predictions]
                df['Probabilité'] = probabilities
                
                # Statistiques
                st.subheader("📊 Résultats")
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    good_wines = sum(predictions == 1)
                    st.metric("Vins de Bonne Qualité", f"{good_wines}/{len(predictions)}")
                
                with col2:
                    avg_prob = probabilities.mean()
                    st.metric("Probabilité Moyenne", f"{avg_prob:.1%}")
                
                with col3:
                    st.metric("Total Vins Analysés", len(predictions))
                
                # Graphique des résultats
                fig = px.pie(values=[good_wines, len(predictions)-good_wines], 
                            names=['Bon Vin', 'Mauvais Vin'],
                            title="Distribution des Prédictions",
                            color_discrete_sequence=['green', 'red'])
                st.plotly_chart(fig, use_container_width=True)
                
                # Affichage des résultats
                st.write("### Résultats Détaillés")
                st.dataframe(df[['Prédiction', 'Probabilité'] + list(df.columns[:3])])
                
                # Téléchargement
                csv = df.to_csv(index=False).encode('utf-8')
                st.download_button(
                    "📥 Télécharger les Résultats (CSV)",
                    csv,
                    f"{wine_type}_predictions.csv",
                    "text/csv"
                )
                
        except Exception as e:
            st.error(f"Erreur lors de la lecture du fichier: {e}")

# Page 3: Comparaison
elif page == "📊 Comparaison":
    st.header("📊 Comparaison Rouge vs Blanc")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🔴 Vin Rouge - Valeurs par défaut")
        red_features = {
            'fixed acidity': 7.4, 'volatile acidity': 0.7, 'citric acid': 0.0,
            'residual sugar': 1.9, 'chlorides': 0.076, 'free sulfur dioxide': 11,
            'total sulfur dioxide': 34, 'density': 0.9978, 'pH': 3.51,
            'sulphates': 0.56, 'alcohol': 9.4
        }
        
        with st.spinner("Prédiction vin rouge..."):
            red_pred, red_prob = predict_quality(red_features, "Rouge")
        
        if red_pred == 1:
            st.success(f"🍷 BON VIN (Probabilité: {red_prob:.1%})")
        else:
            st.error(f"❌ MAUVAIS VIN (Probabilité bon vin: {red_prob:.1%})")
    
    with col2:
        st.subheader("⚪ Vin Blanc - Valeurs par défaut")
        white_features = {
            'fixed acidity': 7.0, 'volatile acidity': 0.27, 'citric acid': 0.36,
            'residual sugar': 20.7, 'chlorides': 0.045, 'free sulfur dioxide': 45,
            'total sulfur dioxide': 170, 'density': 1.0010, 'pH': 3.00,
            'sulphates': 0.45, 'alcohol': 8.8
        }
        
        with st.spinner("Prédiction vin blanc..."):
            white_pred, white_prob = predict_quality(white_features, "Blanc")
        
        if white_pred == 1:
            st.success(f"🍷 BON VIN (Probabilité: {white_prob:.1%})")
        else:
            st.error(f"❌ MAUVAIS VIN (Probabilité bon vin: {white_prob:.1%})")
    
    # Graphique comparatif
    st.markdown("---")
    st.subheader("📈 Comparaison des Probabilités")
    
    fig = go.Figure(data=[
        go.Bar(name='Vin Rouge', x=['Probabilité Bon Vin'], y=[red_prob*100], marker_color='red'),
        go.Bar(name='Vin Blanc', x=['Probabilité Bon Vin'], y=[white_prob*100], marker_color='white')
    ])
    fig.update_layout(yaxis_title="Probabilité (%)", height=400)
    st.plotly_chart(fig, use_container_width=True)
    
    with st.expander("ℹ️ Informations sur les modèles"):
        st.markdown("""
        **Détails des modèles:**
        - **Vin Rouge:** Pipeline Multiple (classification binaire)
        - **Vin Blanc:** Pipeline Polynomiale (classification binaire)
        - **Seuil de classification:** 0.5 (probabilité > 50% = bon vin)
        """)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center'>
    <p>🍷 Application de Prédiction de Qualité du Vin | Modèles entraînés sur données réelles</p>
</div>
""", unsafe_allow_html=True)