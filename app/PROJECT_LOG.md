# Vocalytics Platform — Project Log

## 📊 Estado Atual do Projeto

**Última Atualização**: 28/01/2026 10:46 (America/Sao_Paulo)

---

## ✅ O QUE JÁ FOI FEITO

### Fase 0: Demo Visual (COMPLETED - 100%)
- [x] Projeto React + TypeScript + Vite configurado
- [x] Sistema de UI com shadcn/ui (Tailwind CSS)
- [x] Animações GSAP com ScrollTrigger
- [x] Landing page responsiva com 5 seções
- [x] Navigation component
- [x] Todos os arquivos de configuração

### Fase 1: Foundation (COMPLETED - 100%)
- [x] Criar diretório `backend/`
- [x] Criar `requirements.txt` com todas as dependências
- [x] Criar `requirements-dev.txt` para desenvolvimento
- [x] Criar `Dockerfile` multi-stage para produção
- [x] Criar estrutura FastAPI (`app/__init__.py`, `app/main.py`, `app/config.py`)
- [x] Criar `docker-compose.yml` com PostgreSQL, Redis, MinIO e Backend
- [x] Criar `.env.example` com todas as variáveis de ambiente
- [x] Criar camada de banco de dados (`app/core/database.py`)
- [x] Criar modelos SQLAlchemy (`app/core/models.py`):
  - VocalTake
  - VocalLine
  - VocalSyllable
  - LyricVariant
- [x] Criar schemas Pydantic (`app/core/schemas.py`)
- [x] Criar API endpoints (`app/api/v1/takes.py`)
- [x] Criar endpoint de upload (`app/api/v1/upload.py`)
- [x] Configurar Alembic para migrações (`backend/alembic/`)
- [x] Health check endpoint funcional

### Fase 2: Audio Processing Pipeline - 67%
- [x] Módulo de ingest (loader, normalizer, segmenter)
- [x] Separação vocal (Spleeter + Demucs com fallback)
- [ ] Speech-to-units (paper 2601.10547 - Fairseq)

**Fase 2.1: Audio Ingest Module (COMPLETA - 100%)**
- [x] Criar `backend/app/ingest/` estrutura
- [x] Implementar `loader.py` com funções:
  - `load_audio()`: Carregar áudio com sr configurável
  - `extract_metadata()`: Extrair duração, sample rate, canais, formato
  - `convert_format()`: Converter para formato/sample rate alvo
- [x] Implementar `normalizer.py` com funções:
  - `normalize_audio()`: Normalização peak/RMS com detecção de clipping
  - `detect_clipping()`: Identificar regiões com clipping
  - `pad_or_trim()`: Ajustar para duração alvo
- [x] Implementar `segmenter.py` com funções:
  - `split_on_silence()`: Dividir em regiões de silêncio
  - `segment_by_duration()`: Segmentação de duração fixa
  - `detect_voiced_regions()`: Detecção voiced/unvoiced baseada em energia

**Fase 2.2: Vocal Separation Module (COMPLETA - 100%)**
- [x] Criar `backend/app/separation/` estrutura
- [x] Implementar `models.py` com:
  - `SeparationModel`: Enum com SPLEETER e DEMUCS
  - `SeparationConfig`: Configuração completa (modelo, fallback, stems, etc.)
  - `SeparationResult`: Objeto de resultado com caminhos, métricas e tempo
- [x] Implementar `separator.py` com:
  - `separate_audio()`: Interface principal para separação
  - `separate_audio_with_fallback()`: Fallback automático Spleeter → Demucs
- [x] Implementar `spleeter.py`:
  - Wrapper para Spleeter (modelo primário)
  - Suporte para 2, 4 ou 5 stems
  - Verificação de arquivos gerados
- [x] Implementar `demucs.py`:
  - Wrapper para Demucs (modelo fallback)
  - Execução via subprocess com timeout
  - Suporte para 2, 4 ou 5 stems
- [x] Implementar `metrics.py` com:
  - `calculate_snr()`: Signal-to-Noise Ratio em dB
  - `calculate_energy_ratio()`: Equilíbrio energético vocal/instrumental
  - `calculate_sdr()`: Signal-to-Distortion Ratio em dB
  - `calculate_spectral_convergence()`: Diferença espectral
- [x] Adicionar dependências ao `requirements.txt`:
  - `spleeter>=2.3.0`
  - `demucs>=4.0.0`

### Documentação
- [x] PLATFORM_ROADMAP.md
- [x] TASKS_MASTER.md
- [x] docs/*.md (api-contract, database-schema, vmal-algorithms, llm-prompts, deployment, development)

---

## ❌ O QUE NÃO FOI FEITO AINDA

### Pipeline de Áudio (Fase 2 - 33% restante)
- [x] Módulo de ingest (loader, normalizer, segmenter) ✅
- [x] Separação vocal (Spleeter + Demucs) ✅
- [ ] Speech-to-units (paper 2601.10547 - Fairseq)

### VMAL Engine (Fase 3 - Não Iniciado)
- [ ] Unit grouping
- [ ] Duration calculation
- [ ] Stress estimation
- [ ] Vowel classification
- [ ] Line segmentation

### Lyric Generation (Fase 4 - Não Iniciado)
- [ ] Prompt engineering
- [ ] LLM integration
- [ ] Constraint validation
- [ ] Variant generation

### Integração (Fase 5 - Não Iniciado)
- [ ] Backend-Frontend connection
- [ ] WebSocket real-time
- [ ] File upload API

---

## 📋 RESUMO POR FASE (TASKS_MASTER.md)

| Fase | Status | Progresso |
|------|--------|-----------|
| **Fase 0 - Demo Visual** | ✅ Completo | 100% |
| **Fase 1 - Foundation** | ✅ Completo | 100% |
| **Fase 2 - Audio Pipeline** | 🔄 Em Andamento | 67% |
| **Fase 3 - VMAL Engine** | ❌ Não iniciada | 0% |
| **Fase 4 - Lyric Generation** | ❌ Não iniciada | 0% |
| **Fase 5 - Integration** | ❌ Não iniciada | 0% |
| **Fase 6 - Polish** | ❌ Não iniciada | 0% |

---

## 🎯 PRÓXIMA TAREFA (Tarefa Immediately)

### Continuar Fase 2.3: Speech-to-Units

**Objetivo**: Implementar extração de unidades de fala (speech-to-units) usando paper 2601.10547

**Passos**:
1. Pesquisar paper 2601.10547 (Speech-to-Units)
2. Avaliar implementação Fairseq
3. Configurar modelo de extração de unidades (HuBERT)
4. Implementar extração com timing preservado
5. Adicionar confidence scores
6. Armazenar sequência de unidades

**Dependências**: fairseq, torch, transformers, huggingface_hub

---

## 📝 MEMÓRIA DO PROJETO

### Decisões Técnicas Documentadas
- Backend: FastAPI (async, modern Python)
- Database: PostgreSQL
- ORM: SQLAlchemy 2.0
- Frontend: React + TypeScript + Vite
- Styling: Tailwind CSS + shadcn/ui
- Animations: GSAP
- Audio: librosa (análise), soundfile (I/O), torchaudio
- Vocal Separation: Spleeter (primário) + Demucs (fallback)
- VMAL: Heurística baseada em energia+duração

### Resources Salvos
- Paper: 2601.10547 (Speech-to-Units)
- Algoritmos VMAL documentados em `docs/vmal-algorithms.md`
- Prompts LLM documentados em `docs/llm-prompts.md`

### Próximos Passos Imediatos
1. Continuar Fase 2.3: Speech-to-Units
2. Implementar pipeline completo de processamento de áudio
3. Integrar módulos de ingest + separação + speech-to-units
4. Iniciar Fase 3: VMAL Engine

---

## 📈 Progresso Total do Projeto

```
██████████████████████████████░░░░░  53% (Fase 0-1 + 2.1-2.2)
░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░  0% (Fase 2.3-6)
```

**Status**: Fase 2.2 (Vocal Separation) completa! Módulo de separação com Spleeter + Demucs implementado.
**Próximo**: Continuar Fase 2.3 - Speech-to-Units