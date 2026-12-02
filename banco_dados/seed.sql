-- ============================================================================
-- SNE safe — Dados iniciais (SEED)
-- Popula o banco com canteiros, catalogo de EPIs, estoque fisico e usuarios
-- de exemplo. Rode APOS o schema.sql.
-- ============================================================================

-- ------------------------------------------------------------
-- Canterios de obra
-- ------------------------------------------------------------
INSERT INTO sites (id, nome, adesao, alerta) VALUES
  ('s1', 'Obra Central - Setor A', 87, FALSE),
  ('s2', 'Residencial Verde - Setor B', 62, TRUE),
  ('s3', 'Comercial Sul - Setor C', 91, FALSE),
  ('s4', 'Ponte Norte - Setor D', 48, TRUE),
  ('s5', 'Galpao Logistico - Setor E', 74, FALSE)
ON CONFLICT (id) DO NOTHING;

-- ------------------------------------------------------------
-- Catalogo de EPIs (8 itens, mesmos do frontend)
-- ------------------------------------------------------------
INSERT INTO epis (id, nome, categoria, emoji, uso) VALUES
  ('capacete', 'Capacete de seguranca', 'cabeca', '🪖', 'Protege contra impactos, objetos caindo e choques eletricos.'),
  ('oculos', 'Oculos de protecao', 'olhos', '👓', 'Protege os olhos contra particles, poeira e respingos.'),
  ('prot-ouvido', 'Protetor auricular', 'ouvido', '🎧', 'Reduz exposicao a ruidos acima de 85 dB.'),
  ('mascara', 'Mascara / Respirador', 'respiratorio', '😷', 'Protege vias respiratorias contra poeira e vapores.'),
  ('luvas', 'Luvas de protecao', 'maos', '🧤', 'Protege mãos contra cortes e produtos quimicos.'),
  ('botas', 'Botas de seguranca', 'pes', '🥾', 'Protege pes contra quedas e perfuracoes.'),
  ('cinto', 'Cinto de seguranca', 'quedas', '⛓️', 'Indispensavel para trabalho acima de 2 metros.'),
  ('facial', 'Protetor facial', 'olhos', '🛡️', 'Protege o rosto contra respingos e particles.')
ON CONFLICT (id) DO NOTHING;

-- ------------------------------------------------------------
-- Estoque fisico do almoxarifado (quantidade disponível)
-- ------------------------------------------------------------
INSERT INTO estoque_fisico (epi_id, quantidade) VALUES
  ('capacete', 50),
  ('oculos', 60),
  ('prot-ouvido', 40),
  ('mascara', 45),
  ('luvas', 70),
  ('botas', 35),
  ('cinto', 25),
  ('facial', 30)
ON CONFLICT (epi_id) DO UPDATE SET quantidade = EXCLUDED.quantidade;

-- ------------------------------------------------------------
-- Usuarios de exemplo (senhas em hash SHA-256: "123456")
-- ------------------------------------------------------------
-- Senha: 123456 -> sha256 = 8d969eef68ad323e748969497e7f3a2b...
INSERT INTO usuarios (id, nome, email, senha, tipo, funcao, obra, telefone, matricula, turno, criado_em) VALUES
  ('u1', 'João Silva', 'joao@obra.com', '8d969eef68ad323e748969497e7f3a2b', 'trabalhador', 'Pedreiro', 'Obra Central - Setor A', '(11) 99999-0001', 'MAT-001', 'Manhã', '2026-01-10T08:00:00'),
  ('u2', 'Maria Santos', 'maria@obra.com', '8d969eef68ad323e748969497e7f3a2b', 'trabalhador', 'Servente', 'Residencial Verde - Setor B', '(11) 99999-0002', 'MAT-002', 'Tarde', '2026-01-12T08:00:00'),
  ('u3', 'Carlos Oliveira', 'carlos@obra.com', '8d969eef68ad323e748969497e7f3a2b', 'almoxarife', 'Encarregado', 'Obra Central - Setor A', '(11) 99999-0003', 'MAT-003', 'Manhã', '2026-01-08T08:00:00'),
  ('u4', 'Ana Pereira', 'ana@obra.com', '8d969eef68ad323e748969497e7f3a2b', 'trabalhador', 'Eletricista', 'Ponte Norte - Setor D', '(11) 99999-0004', 'MAT-004', 'Noite', '2026-01-15T08:00:00'),
  ('u5', 'Roberto Lima', 'roberto@obra.com', '8d969eef68ad323e748969497e7f3a2b', 'almoxarife', 'Almoxarife', 'Comercial Sul - Setor C', '(11) 99999-0005', 'MAT-005', 'Integral', '2026-01-05T08:00:00')
ON CONFLICT (email) DO NOTHING;

-- ------------------------------------------------------------
-- Comentario de uso
-- ------------------------------------------------------------
-- Para testar o login no frontend, use:
--   Email: joao@obra.com   Senha: 123456
--   Email: maria@obra.com  Senha: 123456
--   Email: carlos@obra.com Senha: 123456 (almoxarife)
