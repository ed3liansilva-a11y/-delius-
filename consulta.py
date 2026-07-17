import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

def consultar_produtos():
    consulta_janela = tk.Tk()
    consulta_janela.title("Consulta de Produtos - ESTOQUE JUMBO")

    tk.Label(consulta_janela, text="Nome").grid(row=0, column=0, padx=5, pady=5)
    consulta_nome = tk.Entry(consulta_janela)
    consulta_nome.grid(row=0, column=1, padx=5, pady=5)

    tk.Label(consulta_janela, text="Categoria").grid(row=1, column=0, padx=5, pady=5)
    consulta_categoria = tk.Entry(consulta_janela)
    consulta_categoria.grid(row=1, column=1, padx=5, pady=5)

    def executar_consulta():
        nome = consulta_nome.get()
        categoria = consulta_categoria.get()

        conn = sqlite3.connect('estoque_jumbo.db')
        cursor = conn.cursor()

        query = "SELECT p.ID, p.Nome, p.Descricao, p.Preco, p.Categoria, e.Quantidade FROM Produtos p JOIN Estoque e ON p.ID = e.ProdutoID WHERE 1=1"
        params = []

        if nome:
            query += " AND p.Nome LIKE ?"
            params.append(f"%{nome}%")
        
        if categoria:
            query += " AND p.Categoria LIKE ?"
            params.append(f"%{categoria}%")

        cursor.execute(query, params)
        resultados = cursor.fetchall()
        conn.close()

        for i in tree.get_children():
            tree.delete(i)
        
        for row in resultados:
            tree.insert("", tk.END, values=row)

    botao_executar_consulta = tk.Button(consulta_janela, text="Consultar", command=executar_consulta)
    botao_executar_consulta.grid(row=2, column=1, pady=10)

    colunas = ("ID", "Nome", "Descrição", "Preço", "Categoria", "Quantidade")
    tree = ttk.Treeview(consulta_janela, columns=colunas, show="headings")

    for col in colunas:
        tree.heading(col, text=col)
        tree.column(col, width=100)

    tree.grid(row=3, column=0, columnspan=2, padx=10, pady=10, sticky="nsew")

    consulta_janela.mainloop()

if __name__ == "__main__":
    consultar_produtos()
    