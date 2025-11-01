import pdfplumber
import json

certificates = []
# Abre o arquivo PDF
with pdfplumber.open('Certificados.pdf') as pdf:
    # Itera sobre cada página
    for i, page in enumerate(pdf.pages):
        text = page.extract_text() # Extrai o texto da página
        
        # Tenta encontrar o nome entre duas frases fixas
        try:
            start = text.index('CERTIFICAMOS QUE') + len('CERTIFICAMOS QUE')
            end = text.index('participou da 5ª Edição')
            
            # Limpa e extrai o nome
            name = text[start:end].strip()
            
            certificates.append({
                'name': name,
                'page': i + 1 # Salva o número da página (começando em 1)
            })
        except ValueError:
            # Se não encontrar o padrão, ignora a página
            continue

# Salva os dados extraídos em um arquivo JSON
with open('data.json', 'w', encoding='utf-8') as f:
    json.dump(certificates, f, ensure_ascii=False, indent=2)

print(f"{len(certificates)} certificados extraídos e salvos em data.json")