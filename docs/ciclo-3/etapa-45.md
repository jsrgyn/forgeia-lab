# 45 — Preferências e escalonamento

Base 95a9827d95bcc66a64669deae622b9d8d368f3f4. Roteiro no índice. backlog.py registra notificações junto com a demanda. notify45.py opera o diário imutável com RLS e a matriz de papéis. admin.py, Admin.jsx e Notify.jsx expõem preferências pessoais em simulação e homologação locais.

## Operação

1. Preparar conforme 43. Executar `sh lab32 build`, `FORGEIA_ENV=simulation sh lab32 up` e `FORGEIA_ENV=simulation sh lab32 portal`. Em 127.0.0.1 porta 4232 entrar como Ana. Abrir Administração → Notificações.
2. Selecionar Aprovação, SMS, conta lógica local, alternativa Interna, severidade Todas e fuso do destinatário. Definir início e fim do silêncio em horas, iguais para desativar. Configurar intervalo em minutos e orçamento total de tentativas simuladas por preferência. Trocar configuração preserva o consumo. Ativar consentimento e lembrete. Salvar. Uma preferência por evento e pessoa, vinculada ao setor. Resumo aguarda um intervalo e reúne eventos elegíveis numa tentativa. Para revogar, desmarcar autorização e salvar.
3. Como Lia, cadastrar e especificar demanda com regras. Voltar a Ana e processar a fila local. Produto recebe porque deve revisar a especificação. Outros pedidos de aprovação seguem o papel da transição, excluindo o autor. Incidentes e devoluções são destinados à Autoria. Só há avisos com preferência registrada. Conferir motivo no histórico pessoal. Apenas a leitura interna explicitamente confirmada recebe Lido.
4. Processar de novo após o intervalo para emitir o lembrete. Aprovar ou devolver na fila cancela avisos pendentes dessa revisão. Sem decisão, o próximo intervalo permite escalonar para o canal alternativo autorizado do mesmo destinatário. O operador aciona o processamento no laboratório. Não há serviço externo de agendamento.
5. No simulador testar falha, incerto, revogada para Web Push e modelo ausente para WhatsApp. Falha definitiva permite alternativa. Incerto exige conciliação manual e não gera nova tentativa. Horário de silêncio adia. Sem orçamento ou consentimento há omissão. A assinatura revogada desativa o consentimento. Para reverter cancelar as preferências e voltar às imagens da 44.

## Alcance por canal

Todos os transportes desta fila são simuladores em memória, sem tráfego, assinatura real de navegador ou cobrança. A carga externa genérica não contém código de demanda, pessoa, diagnóstico ou link de aprovação. O registro mantém a impressão digital. Enviado, Aceito e Entregue são eventos distintos. Comprovantes locais assinados usam ID, timestamp e corpo original da etapa 41. Os contratos dos fornecedores exigem homologação de autenticação e de callbacks próprios antes de qualquer ativação externa.

- Interna usa o histórico do portal. E-mail gera envelope fictício, com teste SMTP independente na etapa 44.
- [SMS](https://www.twilio.com/docs/messaging/api/message-resource) mapeia To, From e Body. [WhatsApp Business](https://developers.facebook.com/docs/whatsapp/cloud-api/reference/messages) mapeia destinatário e modelo forgeia_aviso com idioma. Aprovação de modelo e [estados](https://developers.facebook.com/docs/whatsapp/cloud-api/webhooks/components) apenas simulados.
- [Web Push](https://www.rfc-editor.org/rfc/rfc8030) modela TTL, conteúdo genérico e revogação, sem envio para um navegador. Equipe mapeia text no contrato de [webhook Slack](https://api.slack.com/messaging/webhooks). Sem contas comerciais ou integrações reais verificadas.

## Testes

Com `. ./engine.sh`, executar `docker exec -i forgeia33-simulation-api-1 python - < tests/notify45.py` e `node tests/tela45.mjs`. Transação revertida com relógio simulado. Ana recebeu aviso e lembrete, a aprovação cancelou o escalonamento. Ausência de consentimento omitiu, silêncio adiou, opt-out cancelou, falha usou Interna, confirmação registrou Lido, incerto não duplicou consumo. Verificados seis canais, modelo ausente, assinatura revogada, resumo de dois eventos, orçamento esgotado e comprovante inválido. Chromium 390 px conferiu configuração sem consentimento pré-marcado.

Regressão passou com webhooks41.py, service40.py, inbox42.py e tela42.mjs (D900004), metrics.mjs, rls.py, connectors39.py, tela34.mjs, tela32.mjs e profiles32.py. Sete dimensões sem falhas e três perfis isolados.
