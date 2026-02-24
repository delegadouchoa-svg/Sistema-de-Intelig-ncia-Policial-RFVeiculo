# 🚔 Sistema de Inteligência Policial - PE

<div align="center">
  <img src="https://img.shields.io/badge/version-2.0-blue" alt="Version 2.0">
  <img src="https://img.shields.io/badge/python-3.8%2B-green" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/license-MIT-orange" alt="MIT License">
</div>

<p align="center">
  <strong>Sistema avançado de análise de dados para inteligência policial</strong><br>
  Processa 40.000+ registros de roubos e furtos de veículos em segundos
</p>

## 📋 Sobre o Projeto

Este sistema foi desenvolvido para auxiliar na análise de dados de ocorrências policiais de Pernambuco, especificamente focando em roubos e furtos de veículos. O sistema utiliza técnicas de processamento de linguagem natural e análise estatística para:

- 🔍 **Classificar automaticamente** ocorrências por tipo de crime
- 📊 **Gerar insights estratégicos** para tomada de decisão
- 🗺️ **Mapear áreas críticas** e rotas criminosas
- 📈 **Produzir relatórios interativos** em HTML
- 🔄 **Cruzar dados** de roubos com veículos recuperados

## ✨ Funcionalidades

### 1. **Análise Inteligente de Ocorrências**
- Identifica automaticamente 15+ tipos de modus operandi
- Classifica por nível de risco (Crítico, Alto, Médio, Baixo)
- Extrai tags como: `ARMA_FOGO`, `VIOLENCIA`, `CHAVE_FALSA`, `DUPLA_GRUPO`, etc.

### 2. **Processamento em Massa**
- Analisa 40.015 registros em menos de 2 minutos
- Barra de progresso em tempo real
- Amostragem inteligente para estatísticas rápidas

### 3. **Cruzamento de Dados**
- Relaciona roubos com veículos recuperados
- Calcula taxa de recuperação por município
- Identifica possíveis rotas criminosas

### 4. **Relatórios Interativos**
- Dashboard HTML moderno e responsivo
- Gráficos dinâmicos com Chart.js
- Busca em tempo real nos 40k registros
- Filtros por nível de risco
- Abas organizadas (Dados, Insights, Estatísticas)

## 🚀 Como Usar

### Pré-requisitos

```bash
# Instalar dependências
pip install pandas numpy openpyxl tqdm
