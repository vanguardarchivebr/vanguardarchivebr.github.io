# Política de dados
Projeto comunitário não oficial. © Bushiroad.
Fontes: https://en.cf-vanguard.com/vg_guideline/ e https://cf-vanguard.com/vg_guideline/
Não distribuir imagens em lote nem incorporá-las em aplicações sem autorização aplicável. Colaborações exigem atenção aos direitos de terceiros.
Até confirmar licença e acesso autorizado, utilizar links para páginas oficiais, sem copiar imagens ou textos integrais em massa.
O importador aceita exportação JSON autorizada. Executar primeiro sem --apply.
Validação estrutural não prova identidade. Os registros iniciais precisam de auditoria individual.
A atualização automática de fontes externas permanece desativada até confirmação de permissões.

## Fluxo editorial
`catalog-pending.json` guarda candidatos não verificados; `catalog.json` contém somente registros aprovados. Após auditoria individual e confirmação de direitos, remover o candidato da fila e importar o registro aprovado no mesmo commit. A fila não é exibida pela interface. O CI valida estrutura e duplicidade entre arquivos, não autenticidade. Catálogo vazio é permitido durante preparação.

## Campos ampliados
Power, Shield, Critical, raça, tipo, resumo editorial de habilidades, lore e frase de impacto são opcionais; ausência não implica zero. Identidade verificada não implica imagem ou legalidade atual verificadas. Importação exige schemaVersion 1 e authorizedExport true como declaração do operador, não prova de licença. Execute sem --apply primeiro.
