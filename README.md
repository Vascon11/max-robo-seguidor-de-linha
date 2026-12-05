# Max: robô seguidor de linha

Projeto A3 em grupo, na Universidade São Judas Tadeu. Um robô com **PIC16F627A**, programado em **Assembly**, com sensores ópticos, sensores de luz, microfone, alto-falante e duas pontes H em placa perfurada. **Aprovado em dezembro de 2026.**

![Foto em família dos drivers](fotos/foto-em-familia-drivers.jpg)

O percurso completo da apresentação rodou o programa base do professor, adaptado pelo grupo (PWM, um sensor de luz, meia volta pulsada e novo tratamento do cruzamento). Ele não está publicado aqui por ser material do professor.

📋 **[Relatório dos perrengues](RELATORIO_DOS_PERRENGUES.md)**: tudo o que deu errado e como resolvemos.

## Vídeos
- [Max, estrela do rock](videos/max-estrela-do-rock.mp4): o vídeo com o painel de Assembly (animação ilustrativa, não é leitura do PIC).
- [A volta que valeu a aprovação](videos/a-volta-que-valeu-a-aprovacao.mp4)
- [Primeiros passos do Max](videos/primeiros-passos-do-max.mp4)
- [Tour pelo avesso da placa](videos/tour-pelo-avesso-da-placa.mp4)

## Pastas
| Pasta | Conteúdo |
|---|---|
| `firmware/` | Códigos em Assembly (`.asm`) e binários (`.hex`) |
| `hardware/` | Modelo 3D (`robo-3d.html`) e pista A4 para testes |
| `simulacao/` | Simulações em Python da fonte, cabos, motores e sensores |
| `fotos/`, `videos/` | O Max do nascimento à pista |

## Firmware
| Arquivo | Situação |
|---|---|
| `seguir_linha_para` | Segue a linha; **testado no robô** |
| `seguir_linha_suave` | Curva suave; só simulado |
| `max_proprio` | Percurso completo escrito a partir do enunciado; sem teste confirmado no robô |
| `seguir_linha_para_105` | Testado e descartado (mal andava) |
| `seguir_linha_para_112`, `seguir_linha_2vel` | Nunca gravados |
| `teste_entradas`, `led_pisca*` | Testes de bancada |

Montagem com `gpasm`, gravação com PICkit 3 (chip configurado como 16F627A).

## Pinos
| Pino do PIC | Função |
|---|---|
| RA0 / RA1 | óptico direito / esquerdo (preto = 0, branco = 1) |
| RA2 | microfone |
| RA3 / RA4 | sensores de luz |
| RB0, RB1 | motor direito |
| RB2, RB3 | motor esquerdo |
| RB4 | alto-falante |
