import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

# Variável para armazenar o estado anterior do estoque
estoque_anterior = {}

def consultar_produtos():
    consulta_janela = tk.Tk()
    consulta_janela.title("Consulta de Produtos - ESTOQUE")
    consulta_janela.geometry("800x500")  # Define o tamanho inicial da janela

    # Configurar o layout da janela para expandir widgets
    consulta_janela.grid_rowconfigure(3, weight=1)
    consulta_janela.grid_columnconfigure(1, weight=1)

    tk.Label(consulta_janela, text="Nome").grid(row=0, column=0, padx=5, pady=5, sticky="w")
    consulta_nome = tk.Entry(consulta_janela)
    consulta_nome.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

    tk.Label(consulta_janela, text="Categoria").grid(row=1, column=0, padx=5, pady=5, sticky="w")
    consulta_categoria = tk.Entry(consulta_janela)
    consulta_categoria.grid(row=1, column=1, padx=5, pady=5, sticky="ew")

    def executar_consulta():
        nome = consulta_nome.get().strip()
        categoria = consulta_categoria.get().strip()

        conn = sqlite3.connect('estoque_jumbo.db')
        cursor = conn.cursor()

        # Monta a query básica com o JOIN
        query = "SELECT p.ID, p.Nome, p.Descricao, p.Preco, p.Categoria, e.Quantidade FROM Produtos p JOIN Estoque e ON p.ID = e.ProdutoID WHERE 1=1"
        params = []

        # Adiciona as condições conforme os campos preenchidos
        if nome:
            query += " AND p.Nome LIKE ?"
            params.append(f"%{nome}%")
        
        if categoria:
            query += " AND p.Categoria LIKE ?"
            params.append(f"%{categoria}%")

        cursor.execute(query, params)
        resultados = cursor.fetchall()
        conn.close()

        # Limpa os resultados anteriores da tabela
        for i in tree.get_children():
            tree.delete(i)

        # Insere os novos resultados
        if resultados:
            for row in resultados:
                tree.insert("", tk.END, values=row)
        else:
            messagebox.showinfo("Consulta", "Nenhum produto encontrado com esses critérios.")

    def editar_produto():
        selected_item = tree.selection()
        if selected_item:
            item = tree.item(selected_item)
            values = item['values']
            editar_janela = tk.Toplevel(consulta_janela)
            editar_janela.title("Editar Produto")

            tk.Label(editar_janela, text="Nome").grid(row=0, column=0, padx=5, pady=5)
            entry_nome = tk.Entry(editar_janela)
            entry_nome.grid(row=0, column=1, padx=5, pady=5)
            entry_nome.insert(0, values[1])

            tk.Label(editar_janela, text="Descrição").grid(row=1, column=0, padx=5, pady=5)
            entry_descricao = tk.Entry(editar_janela)
            entry_descricao.grid(row=1, column=1, padx=5, pady=5)
            entry_descricao.insert(0, values[2])

            tk.Label(editar_janela, text="Preço").grid(row=2, column=0, padx=5, pady=5)
            entry_preco = tk.Entry(editar_janela)
            entry_preco.grid(row=2, column=1, padx=5, pady=5)
            entry_preco.insert(0, values[3])

            tk.Label(editar_janela, text="Categoria").grid(row=3, column=0, padx=5, pady=5)
            entry_categoria = tk.Entry(editar_janela)
            entry_categoria.grid(row=3, column=1, padx=5, pady=5)
            entry_categoria.insert(0, values[4])

            tk.Label(editar_janela, text="Quantidade").grid(row=4, column=0, padx=5, pady=5)
            entry_quantidade = tk.Entry(editar_janela)
            entry_quantidade.grid(row=4, column=1, padx=5, pady=5)
            entry_quantidade.insert(0, values[5])

            def salvar_alteracoes():
                nome = entry_nome.get()
                descricao = entry_descricao.get()
                preco = entry_preco.get()
                categoria = entry_categoria.get()
                quantidade = entry_quantidade.get()

                conn = sqlite3.connect('estoque_jumbo.db')
                cursor = conn.cursor()
                cursor.execute('''
                UPDATE Produtos
                SET Nome = ?, Descricao = ?, Preco = ?, Categoria = ?
                WHERE ID = ?
                ''', (nome, descricao, preco, categoria, values[0]))

                cursor.execute('''
                UPDATE Estoque
                SET Quantidade = ?
                WHERE ProdutoID = ?
                ''', (quantidade, values[0]))

                conn.commit()
                conn.close()

                executar_consulta()
                editar_janela.destroy()

            btn_salvar = tk.Button(editar_janela, text="Salvar", command=salvar_alteracoes)
            btn_salvar.grid(row=5, column=1, pady=10)

    def atualizar_estoque():
        global estoque_anterior

        conn = sqlite3.connect('estoque_jumbo.db')
        cursor = conn.cursor()
        cursor.execute('SELECT ProdutoID, Quantidade FROM Estoque')
        estoque_atual = {row[0]: row[1] for row in cursor.fetchall()}
        conn.close()

        # Armazena o estado atual do estoque como "estoque anterior"
        estoque_anterior = estoque_atual
        executar_consulta()
        messagebox.showinfo("Atualizar Estoque", "Estoque atualizado com sucesso.")

    def consultar_produtos_menos_vendidos():
        if not estoque_anterior:
            messagebox.showwarning("Atenção", "Por favor, atualize o estoque antes de consultar os menos vendidos.")
            return

        conn = sqlite3.connect('estoque_jumbo.db')
        cursor = conn.cursor()

        cursor.execute('''
        SELECT p.ID, p.Nome, p.Descricao, p.Preco, p.Categoria, e.Quantidade
        FROM Produtos p
        JOIN Estoque e ON p.ID = e.ProdutoID
        ''')
        estoque_atual = cursor.fetchall()
        conn.close()

        # Comparar estoque atual com o anterior
        produtos_parados = [produto for produto in estoque_atual if estoque_anterior.get(produto[0], 0) == produto[5]]

        for i in tree.get_children():
            tree.delete(i)
        
        for produto in produtos_parados:
            tree.insert("", tk.END, values=produto)

        messagebox.showinfo("Menos Vendidos", "Produtos que não foram vendidos estão listados.")

    botao_executar_consulta = tk.Button(consulta_janela, text="Consultar", command=executar_consulta)
    botao_executar_consulta.grid(row=2, column=1, pady=10, sticky="e")

    botao_editar = tk.Button(consulta_janela, text="Editar", command=editar_produto)
    botao_editar.grid(row=4, column=0, pady=10)

    botao_atualizar = tk.Button(consulta_janela, text="Atualizar Estoque", command=atualizar_estoque)
    botao_atualizar.grid(row=5, column=0, columnspan=2, pady=10)

    botao_menos_vendidos = tk.Button(consulta_janela, text="Menos Vendidos", command=consultar_produtos_menos_vendidos)
    botao_menos_vendidos.grid(row=6, column=0, columnspan=2, pady=10)

    colunas = ("ID", "Nome", "Descrição", "Preço", "Categoria", "Quantidade")
    tree = ttk.Treeview(consulta_janela, columns=colunas, show="headings")

    for col in colunas:
        tree.heading(col, text=col)
        tree.column(col, width=120, anchor="center")  # Ajusta a largura das colunas

    tree.grid(row=3, column=0, columnspan=2, padx=10, pady=10, sticky="nsew")

    consulta_janela.mainloop()

def criar_tabela_vendas():
    conn = sqlite3.connect('estoque_jumbo.db')
    cursor = conn.cursor()

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Vendas (
        ID INTEGER PRIMARY KEY AUTOINCREMENT,
        ProdutoID TEXT NOT NULL,
        QuantidadeVendida INTEGER NOT NULL,
        DataVenda TEXT NOT NULL,
        FOREIGN KEY (ProdutoID) REFERENCES Produtos(ID)
    )
    ''')

    conn.commit()
    conn.close()

# Chame essa função para criar a tabela de vendas
criar_tabela_vendas()

if __name__ == "__main__":
    consultar_produtos()
