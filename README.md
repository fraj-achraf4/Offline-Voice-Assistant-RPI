# 🎙️ Assistant Vocal Embarqué & Domotique (Offline AI)

Ce projet transforme un Raspberry Pi en un assistant vocal intelligent **100% hors-ligne**. Il permet de contrôler des périphériques (LEDs), de gérer la musique et d'obtenir des informations vocales sans qu'aucune donnée ne soit envoyée vers le Cloud, garantissant une confidentialité totale.

## 🚀 Fonctionnalités

* **Reconnaissance Vocale Offline** : Utilise le moteur **Vosk** (modèle Kaldi) pour une transcription rapide et locale.
* **Contrôle Domotique** : Pilotage de composants physiques via les ports **GPIO** (LEDs simulées ici).
* **Lecteur Musical** : Commandes vocales pour lire, arrêter et changer de piste (MP3).
* **Synthèse Vocale (TTS)** : Réponses audibles via **eSpeak**.
* **Mode Service** : Système de verrouillage/déverrouillage des commandes (Wake Word / Mot de passe).

## 🛠️ Matériel Requis

* Raspberry Pi (3B+ ou 4 recommandé).
* Microphone USB.
* Haut-parleur (Jack ou USB).
* 2x LEDs + 2x Résistances (220Ω).
* Câbles de connexion (Jumpers).

### Câblage GPIO
* **LED 1** : Pin GPIO 18
* **LED 2** : Pin GPIO 23

## 📦 Installation

### 1. Pré-requis système
Installez les dépendances système nécessaires pour l'audio et la synthèse vocale :
```bash
sudo apt-get update
sudo apt-get install python3-pyaudio libatlas-base-dev espeak mpg123