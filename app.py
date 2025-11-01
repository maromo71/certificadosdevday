# app.py
from flask import Flask, request, send_file, render_template, abort
from thefuzz import process
from PyPDF2 import PdfReader, PdfWriter
import json
import io

app = Flask(__name__)

# Tenta carregar os dados dos certificados
try:
    with open('data.json', 'r', encoding='utf-8') as f:
        certificates = json.load(f)
    # Cria uma lista otimizada apenas com os nomes para a busca
    names = {cert['name']: cert['page'] for cert in certificates}
    print(f"{len(names)} certificados carregados com sucesso.")
except FileNotFoundError:
    print("ERRO: Arquivo 'data.json' não encontrado. Execute o script 'extrator.py' primeiro.")
    names = {} # Inicia vazio se o arquivo não existir

# Rota para a página inicial que mostra o campo de busca
@app.route('/')
def index():
    return render_template('index.html')

# Rota que processa a busca do certificado
@app.route('/search')
def search():
    query = request.args.get('name', '').strip()
    
    if not query:
        # Retorna um erro se o nome estiver em branco
        abort(400, description="O campo de nome não pode estar vazio.")
    
    if not names:
        abort(500, description="A lista de certificados não foi carregada. Verifique o servidor.")

    # Usa 'thefuzz' para encontrar o nome mais parecido, com um score mínimo de 70
    best_match = process.extractOne(query, names.keys(), score_cutoff=70)

    if not best_match:
        # Retorna erro 404 se nenhum nome for encontrado com a similaridade mínima
        abort(404, description=f"Nenhum certificado encontrado para '{query}'. Verifique o nome e tente novamente.")

    # Se encontrou, pega o nome exato e o número da página
    found_name = best_match[0]
    page_number = names[found_name]
    
    # Extrai a página específica do PDF original
    try:
        pdf_reader = PdfReader('Certificados.pdf')
        pdf_writer = PdfWriter()
        
        # O índice das páginas em PyPDF2 começa em 0
        pdf_writer.add_page(pdf_reader.pages[page_number - 1])

        # Salva o novo PDF de uma página em um buffer na memória
        packet = io.BytesIO()
        pdf_writer.write(packet)
        packet.seek(0)

        # Envia o arquivo PDF para o navegador
        return send_file(
            packet, 
            mimetype='application/pdf', 
            as_attachment=False # Faz o PDF abrir no navegador em vez de baixar
        )
    except FileNotFoundError:
        abort(500, description="Arquivo 'Certificados.pdf' não encontrado no servidor.")
    except Exception as e:
        abort(500, description=f"Erro ao processar o PDF: {e}")

# Inicia a aplicação
if __name__ == '__main__':
    app.run(debug=True)