import pandas as pd
import json
from datetime import datetime
from pathlib import Path
import logging
import sys
import webbrowser
from typing import Dict, List
from tqdm import tqdm
import time

# Configurar encoding
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

# --- CONFIGURAÇÕES ---
PATH_CRIMES = r"C:\Users\Policia Civil\Documents\projeto1\roubos e furtos novo.xlsx"
PATH_RECUPERADOS = r"C:\Users\Policia Civil\Documents\projeto1\recuperados roubos e furtos.xlsx"

# --- LOGGING ---
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger(__name__)

class AnalisadorOtimizado:
    """Versão otimizada para 40k registros"""
    
    def __init__(self):
        # Regras compiladas para busca rápida
        self.regras = {
            'ROUBO_ARMA_FOGO': {
                'termos': ['arma', 'revolver', 'pistola', 'fuzil', 'arma de fogo', 'armado', 'calibre'],
                'peso': 10,
                'icone': '🔫',
                'cor': '#dc3545',
                'analise': 'ROUBO COM ARMA DE FOGO'
            },
            'ROUBO_VIOLENCIA': {
                'termos': ['agressao', 'coronhada', 'ameaca', 'violência', 'agressão', 'soco', 'chute', 'espancamento'],
                'peso': 9,
                'icone': '👊',
                'cor': '#dc3545',
                'analise': 'ROUBO COM VIOLÊNCIA'
            },
            'FURTO_QUALIFICADO': {
                'termos': ['chave falsa', 'mixa', 'gazua', 'ligacao direta', 'grampo', 'chave micha', 'destrancou'],
                'peso': 8,
                'icone': '🔑',
                'cor': '#fd7e14',
                'analise': 'FURTO QUALIFICADO'
            },
            'ACAO_DUPLA': {
                'termos': ['dois elementos', 'dupla', 'garupa', 'comparsa', 'dois homens', 'dois indivíduos', 'trio'],
                'peso': 7,
                'icone': '👥',
                'cor': '#6f42c1',
                'analise': 'AÇÃO EM DUPLA'
            },
            'VEICULO_ESTACIONADO': {
                'termos': ['estacionado', 'via publica', 'estava parado', 'estacionamento', 'residência', 'garagem'],
                'peso': 4,
                'icone': '🅿️',
                'cor': '#20c997',
                'analise': 'VEÍCULO ESTACIONADO'
            },
            'ABORDAGEM': {
                'termos': ['abordagem', 'parou', 'fechou', 'cercaram', 'interceptaram', 'bloqueou'],
                'peso': 8,
                'icone': '🚔',
                'cor': '#dc3545',
                'analise': 'ABORDAGEM DIRETA'
            }
        }
        
        # Compilar regex para cada termo (mais rápido)
        import re
        self.patterns = {}
        for codigo, regra in self.regras.items():
            pattern = '|'.join(re.escape(termo) for termo in regra['termos'])
            self.patterns[codigo] = re.compile(pattern, re.IGNORECASE)
    
    def analisar_lote(self, textos: List[str]) -> List[Dict]:
        """Analisa um lote de textos de uma vez (mais rápido)"""
        resultados = []
        
        for texto in textos:
            if pd.isna(texto) or texto == "N/I" or texto == "":
                resultados.append({
                    'tags': ['SEM_INFO'],
                    'analise': 'Sem informações',
                    'score': 0,
                    'cor': '#6c757d'
                })
                continue
            
            texto_str = str(texto)
            tags_encontradas = []
            score_total = 0
            analises = []
            
            # Buscar com regex (mais rápido que loop de strings)
            for codigo, pattern in self.patterns.items():
                if pattern.search(texto_str):
                    tags_encontradas.append(codigo)
                    score_total += self.regras[codigo]['peso']
                    analises.append(self.regras[codigo]['analise'])
            
            if not tags_encontradas:
                resultados.append({
                    'tags': ['NAO_CLASSIFICADO'],
                    'analise': 'Padrão não identificado',
                    'score': 0,
                    'cor': '#6c757d'
                })
                continue
            
            # Análise principal
            analise_principal = list(set(analises))[0] if analises else 'Padrão misto'
            
            # Cor baseada no score
            if score_total >= 15:
                cor = '#dc3545'
            elif score_total >= 10:
                cor = '#fd7e14'
            elif score_total >= 5:
                cor = '#ffc107'
            else:
                cor = '#20c997'
            
            resultados.append({
                'tags': tags_encontradas,
                'analise': analise_principal,
                'score': score_total,
                'cor': cor
            })
        
        return resultados
    
    def gerar_html_resumido(self, df_roubos: pd.DataFrame) -> str:
        """Gera HTML com amostra representativa (mais rápido)"""
        
        # Pegar uma amostra estratificada
        logger.info("Selecionando amostra representativa...")
        
        # Separar por município para garantir representatividade
        amostras = []
        municipios = df_roubos['MUNICÍPIO'].value_counts().head(20).index
        
        for municipio in municipios:
            df_mun = df_roubos[df_roubos['MUNICÍPIO'] == municipio]
            # Pegar até 50 por município
            n_amostra = min(50, len(df_mun))
            amostras.append(df_mun.sample(n=n_amostra, random_state=42))
        
        df_amostra = pd.concat(amostras)
        
        # Se ainda tiver menos que 500, completar
        if len(df_amostra) < 500:
            resto = df_roubos[~df_roubos.index.isin(df_amostra.index)]
            n_faltam = min(500 - len(df_amostra), len(resto))
            if n_faltam > 0:
                df_amostra = pd.concat([df_amostra, resto.sample(n=n_faltam, random_state=42)])
        
        logger.info(f"Analisando amostra de {len(df_amostra)} registros...")
        
        # Analisar a amostra
        textos = df_amostra.get('HISTÓRICO', df_amostra.get('HISTORICO', 'N/I')).tolist()
        analises = self.analisar_lote(textos)
        
        # Estatísticas baseadas no total (não só na amostra)
        total = len(df_roubos)
        
        # Calcular estatísticas aproximadas
        textos_total = df_roubos.get('HISTÓRICO', df_roubos.get('HISTORICO', 'N/I')).tolist()
        
        # Amostra para estatísticas (10% dos dados)
        amostra_stats = textos_total[::10]  # Pega 1 a cada 10
        analises_stats = self.analisar_lote(amostra_stats)
        
        # Estatísticas
        classificados_stats = sum(1 for a in analises_stats if 'NAO_CLASSIFICADO' not in a['tags'])
        taxa_classificacao = (classificados_stats / len(amostra_stats) * 100) if amostra_stats else 0
        
        criticos_stats = sum(1 for a in analises_stats if a['score'] >= 15)
        criticos_estimado = int(criticos_stats * (total / len(amostra_stats)))
        
        # Contagem por tipo (estimada)
        tipos_contagem = {}
        for a in analises_stats:
            for tag in a['tags']:
                if tag not in ['NAO_CLASSIFICADO', 'SEM_INFO']:
                    tipos_contagem[tag] = tipos_contagem.get(tag, 0) + 1
        
        # Multiplicar pelo fator de escala
        fator_escala = total / len(amostra_stats)
        tipos_estimados = {k: int(v * fator_escala) for k, v in tipos_contagem.items()}
        
        # Top municípios (usando dados reais)
        municipios_criticos = {}
        for idx, row in df_roubos.iterrows():
            hist = row.get('HISTÓRICO', row.get('HISTORICO', ''))
            if any(termo in str(hist).lower() for termo in ['arma', 'violência', 'agressão']):
                mun = row.get('MUNICÍPIO', 'N/I')
                municipios_criticos[mun] = municipios_criticos.get(mun, 0) + 1
        
        top_municipios = sorted(municipios_criticos.items(), key=lambda x: x[1], reverse=True)[:10]
        
        # Gerar HTML
        html = f"""
        <!DOCTYPE html>
        <html lang="pt-br">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Relatório de Inteligência - PE</title>
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
            <style>
                :root {{
                    --primary: #0d6efd;
                    --success: #20c997;
                    --warning: #ffc107;
                    --danger: #dc3545;
                    --dark: #212529;
                }}
                
                body {{
                    background: #f8f9fa;
                    font-family: 'Segoe UI', sans-serif;
                }}
                
                .header {{
                    background: linear-gradient(135deg, var(--dark) 0%, #2c3e50 100%);
                    color: white;
                    padding: 2rem 0;
                    margin-bottom: 2rem;
                }}
                
                .stats-card {{
                    background: white;
                    border-radius: 15px;
                    padding: 1.5rem;
                    box-shadow: 0 4px 6px rgba(0,0,0,0.05);
                    height: 100%;
                    transition: transform 0.2s;
                }}
                
                .stats-card:hover {{
                    transform: translateY(-5px);
                    box-shadow: 0 6px 12px rgba(0,0,0,0.1);
                }}
                
                .stats-number {{
                    font-size: 2.5rem;
                    font-weight: 700;
                    color: var(--dark);
                }}
                
                .risk-badge {{
                    display: inline-block;
                    padding: 0.25rem 0.75rem;
                    border-radius: 50px;
                    font-weight: 600;
                    font-size: 0.85rem;
                    color: white;
                }}
                
                .risk-CRITICO {{ background: var(--danger); }}
                .risk-ALTO {{ background: #fd7e14; }}
                .risk-MEDIO {{ background: var(--warning); color: var(--dark); }}
                .risk-BAIXO {{ background: var(--success); }}
                
                .tag {{
                    display: inline-block;
                    padding: 0.2rem 0.5rem;
                    border-radius: 4px;
                    background: #e9ecef;
                    font-size: 0.75rem;
                    margin: 0.1rem;
                    font-weight: 600;
                }}
                
                .table-analise {{
                    background: white;
                    border-radius: 15px;
                    overflow: hidden;
                    box-shadow: 0 4px 6px rgba(0,0,0,0.05);
                }}
                
                .table-analise th {{
                    background: var(--dark);
                    color: white;
                    font-weight: 500;
                    padding: 1rem;
                }}
                
                .table-analise td {{
                    padding: 1rem;
                    vertical-align: middle;
                }}
                
                .score-circle {{
                    width: 35px;
                    height: 35px;
                    border-radius: 50%;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    color: white;
                    font-weight: 700;
                    font-size: 0.9rem;
                }}
                
                .info-box {{
                    background: #e7f3ff;
                    border-left: 4px solid var(--primary);
                    padding: 1rem;
                    border-radius: 8px;
                    margin-bottom: 1rem;
                }}
            </style>
        </head>
        <body>
            <div class="header">
                <div class="container">
                    <h1 class="mb-0">🔍 Relatório de Inteligência - PE</h1>
                    <p class="mb-0 opacity-75">Análise de Roubos e Furtos de Veículos</p>
                    <small>{datetime.now().strftime('%d/%m/%Y %H:%M')}</small>
                </div>
            </div>
            
            <div class="container">
                <!-- Info Box -->
                <div class="info-box">
                    <strong>📊 Análise baseada em {total:,} registros</strong><br>
                    <small class="text-muted">Mostrando amostra representativa de {len(df_amostra)} ocorrências</small>
                </div>
                
                <!-- Cards -->
                <div class="row g-4 mb-5">
                    <div class="col-md-3">
                        <div class="stats-card">
                            <div class="stats-number">{total:,}</div>
                            <div class="text-muted">Total de Registros</div>
                        </div>
                    </div>
                    <div class="col-md-3">
                        <div class="stats-card">
                            <div class="stats-number">{taxa_classificacao:.1f}%</div>
                            <div class="text-muted">Taxa de Classificação</div>
                        </div>
                    </div>
                    <div class="col-md-3">
                        <div class="stats-card">
                            <div class="stats-number">{criticos_estimado:,}</div>
                            <div class="text-muted">Casos Críticos (estimado)</div>
                        </div>
                    </div>
                    <div class="col-md-3">
                        <div class="stats-card">
                            <div class="stats-number">{len(tipos_estimados)}</div>
                            <div class="text-muted">Tipos Identificados</div>
                        </div>
                    </div>
                </div>
                
                <!-- Top Municípios -->
                <div class="row mb-5">
                    <div class="col-12">
                        <div class="card">
                            <div class="card-header bg-white">
                                <h5 class="mb-0">🏆 Top 10 Municípios - Casos com Violência/Arma</h5>
                            </div>
                            <div class="card-body">
                                <div class="row">
        """
        
        for i, (mun, count) in enumerate(top_municipios, 1):
            html += f"""
                                    <div class="col-md-6 mb-2">
                                        <div class="d-flex align-items-center">
                                            <span class="badge bg-danger me-2">{i}</span>
                                            <strong>{mun}</strong>
                                            <span class="ms-auto badge bg-secondary">{count} casos</span>
                                        </div>
                                    </div>
            """
        
        html += """
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
                
                <!-- Tabela de Amostra -->
                <h5 class="mb-3">📋 Amostra de Ocorrências ({} registros)</h5>
                <div class="table-responsive table-analise mb-5">
                    <table class="table">
                        <thead>
                            <tr>
                                <th>Município</th>
                                <th>Bairro</th>
                                <th>Análise</th>
                                <th>Score</th>
                                <th>Tags</th>
                            </tr>
                        </thead>
                        <tbody>
        """.format(len(df_amostra))
        
        # Mostrar a amostra
        for idx, (_, row) in enumerate(df_amostra.iterrows()):
            if idx >= 100:  # Limitar a 100 linhas na tabela
                html += """
                    <tr>
                        <td colspan="5" class="text-center text-muted">
                            ... e mais {} registros (veja o arquivo completo)...
                        </td>
                    </tr>
                """.format(len(df_amostra) - 100)
                break
            
            analise = analises[idx]
            
            # Determinar risco
            if analise['score'] >= 15:
                risco = "CRITICO"
            elif analise['score'] >= 10:
                risco = "ALTO"
            elif analise['score'] >= 5:
                risco = "MEDIO"
            else:
                risco = "BAIXO"
            
            tags_html = ''.join([f'<span class="tag">{t}</span>' for t in analise['tags'][:3]])
            
            html += f"""
                            <tr>
                                <td><strong>{row.get('MUNICÍPIO', 'N/I')}</strong></td>
                                <td>{row.get('BAIRRO', 'N/I')}</td>
                                <td>
                                    <span class="risk-badge risk-{risco}">{risco}</span><br>
                                    <small>{analise['analise']}</small>
                                </td>
                                <td>
                                    <div class="score-circle" style="background-color: {analise['cor']}">
                                        {analise['score']}
                                    </div>
                                </td>
                                <td>{tags_html}</td>
                            </tr>
            """
        
        html += """
                        </tbody>
                    </table>
                </div>
                
                <!-- Resumo dos Tipos -->
                <div class="row mb-5">
                    <div class="col-12">
                        <div class="card">
                            <div class="card-header bg-white">
                                <h5 class="mb-0">📊 Distribuição por Tipo (estimativa)</h5>
                            </div>
                            <div class="card-body">
                                <div class="row">
        """
        
        for tipo, count in sorted(tipos_estimados.items(), key=lambda x: x[1], reverse=True):
            regra = self.regras.get(tipo, {})
            icone = regra.get('icone', '📌')
            html += f"""
                                    <div class="col-md-4 mb-2">
                                        <div class="d-flex align-items-center">
                                            <span class="me-2">{icone}</span>
                                            <strong>{tipo}</strong>
                                            <span class="ms-auto badge bg-primary">{count} casos</span>
                                        </div>
                                    </div>
            """
        
        html += """
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
                
                <!-- Rodapé -->
                <div class="text-center text-muted mb-4">
                    <small>
                        Relatório gerado em {}<br>
                        * Valores marcados com "estimado" são projeções baseadas em amostragem
                    </small>
                </div>
            </div>
            
            <style>
                @media print {{
                    .header, .info-box, .footer {{ 
                        background: white !important;
                        color: black !important;
                    }}
                }}
            </style>
        </body>
        </html>
        """.format(datetime.now().strftime('%d/%m/%Y %H:%M'))
        
        return html
    
    def processar_e_exportar(self):
        """Processa os dados e gera HTML rápido"""
        inicio = time.time()
        
        logger.info("📂 Carregando dados...")
        df_roubos = pd.read_excel(PATH_CRIMES, dtype=str).fillna("N/I")
        
        # Normalizar colunas
        df_roubos.columns = [str(c).upper().strip() for c in df_roubos.columns]
        
        logger.info(f"✅ Carregados: {len(df_roubos)} roubos")
        
        # Gerar HTML
        logger.info("📊 Gerando relatório HTML...")
        html = self.gerar_html_resumido(df_roubos)
        
        # Salvar arquivo
        filename = f"relatorio_inteligencia_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(html)
        
        tempo = time.time() - inicio
        logger.info(f"✅ Relatório salvo: {filename} (tempo: {tempo:.1f}s)")
        
        # Abrir no navegador
        webbrowser.open(f'file://{Path(filename).absolute()}')
        
        return filename

# ============================================================================
# FUNÇÃO PRINCIPAL
# ============================================================================

def main():
    print("\n" + "="*60)
    print("SISTEMA DE INTELIGÊNCIA POLICIAL - PE".center(60))
    print("="*60)
    print("\n1. Processar e gerar relatório HTML")
    print("2. Sair")
    
    opcao = input("\nEscolha: ").strip()
    
    if opcao == "1":
        analisador = AnalisadorOtimizado()
        arquivo = analisador.processar_e_exportar()
        print(f"\n✅ Relatório gerado: {arquivo}")
        print("📱 Abrindo no navegador...")
    
    print("\n👋 Fim do programa")

if __name__ == "__main__":
    main()
