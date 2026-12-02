import re

caminho = '/sessions/charming-festive-hypatia/mnt/outputs/sne-safe-cloud-chat.html'

with open(caminho, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Adicionar constante EMAIL_PROPRIETARIO após API_URL
content = content.replace(
    "const API_URL = 'https://grand-prix-senai-1.onrender.com';",
    "const API_URL = 'https://grand-prix-senai-1.onrender.com';\nconst EMAIL_PROPRIETARIO = 'seu-email@exemplo.com'; // TROQUE PELO SEU E-MAIL REAL"
)

# 2. Adicionar o formulário de contato direto no chat
old_chat_end = '''            <div class="chat-input">
              <input type="text" id="chatInput" placeholder="Digite sua mensagem..." onkeypress="if(event.key==='Enter'){event.preventDefault();enviarMensagem();}">
              <button onclick="enviarMensagem()">Enviar</button>
            </div>
          </div>
        </div>
        </div>
      </div>
      </div>
    </section>'''

new_chat_end = '''            <div class="chat-input">
              <input type="text" id="chatInput" placeholder="Digite sua mensagem..." onkeypress="if(event.key==='Enter'){event.preventDefault();enviarMensagem();}">
              <button onclick="enviarMensagem()">Enviar</button>
            </div>
          </div>
        </div>
        </div>

        <!-- Contato direto por e-mail (qualquer pessoa pode enviar) -->
        <div class="card" style="margin-top:20px;">
          <h3 style="font-size:1.05rem; font-weight:800; color:var(--ink); margin-bottom:14px; display:flex; align-items:center; gap:8px;">📧 Fale com o administrador</h3>
          <p style="color:var(--muted); font-size:0.9rem; margin-bottom:16px;">Qualquer pessoa pode enviar uma mensagem diretamente para o e-mail do responsável pelo SNE safe.</p>
          <form onsubmit="enviarEmailDireto(event)">
            <div class="field" style="margin-bottom:14px;">
              <label>Seu nome</label>
              <input type="text" id="emailNome" placeholder="Como você se chama?" required>
            </div>
            <div class="field" style="margin-bottom:14px;">
              <label>Seu e-mail (opcional)</label>
              <input type="email" id="emailRemetente" placeholder="seu@email.com">
            </div>
            <div class="field" style="margin-bottom:18px;">
              <label>Mensagem</label>
              <textarea id="emailMensagem" rows="4" placeholder="Digite aqui o que deseja comunicar..." required></textarea>
            </div>
            <button type="submit" class="btn-primary">Enviar mensagem por e-mail</button>
          </form>
        </div>
      </div>
      </div>
    </section>'''

content = content.replace(old_chat_end, new_chat_end)

# 3. Adicionar a função enviarEmailDireto antes de /* ========================= Ideias ========================= */
old_ideias_marker = '/* ========================= Ideias ========================= */'
nova_funcao = '''/* ========================= Contato direto por e-mail ========================= */
function enviarEmailDireto(e){
  e.preventDefault();
  const nome = document.getElementById('emailNome').value.trim();
  const remetente = document.getElementById('emailRemetente').value.trim();
  const mensagem = document.getElementById('emailMensagem').value.trim();
  if(!EMAIL_PROPRIETARIO || EMAIL_PROPRIETARIO === 'seu-email@exemplo.com'){
    alert('Configure o EMAIL_PROPRIETARIO no código antes de usar o contato direto.');
    return;
  }
  const assunto = encodeURIComponent('Contato SNE safe - ' + nome);
  const corpo = encodeURIComponent('Nome: ' + nome + '\\nE-mail: ' + (remetente || 'não informado') + '\\n\\nMensagem:\\n' + mensagem);
  const link = 'mailto:' + EMAIL_PROPRIETARIO + '?subject=' + assunto + '&body=' + corpo;
  window.location.href = link;
  document.getElementById('emailNome').value = '';
  document.getElementById('emailRemetente').value = '';
  document.getElementById('emailMensagem').value = '';
  alert('Seu aplicativo de e-mail será aberto para enviar a mensagem.');
}

'''

content = content.replace(old_ideias_marker, nova_funcao + old_ideias_marker)

with open(caminho, 'w', encoding='utf-8') as f:
    f.write(content)

print('Modificações aplicadas com sucesso!')
