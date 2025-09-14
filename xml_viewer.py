import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import xml.etree.ElementTree as ET
from typing import Dict, List, Any

class XMLViewer:
    def __init__(self, root):
        self.root = root
        self.root.title("Visualizador de XML")
        self.root.geometry("1000x700")
        
        self.xml_data = None
        self.filtered_data = []
        
        self.setup_ui()
    
    def setup_ui(self):
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configurar grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # Botão para carregar arquivo
        ttk.Button(main_frame, text="Carregar XML", 
                  command=self.load_xml_file).grid(row=0, column=0, sticky=tk.W, pady=(0, 10))
        
        # Frame de busca
        search_frame = ttk.Frame(main_frame)
        search_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        search_frame.columnconfigure(1, weight=1)
        
        ttk.Label(search_frame, text="Buscar:").grid(row=0, column=0, padx=(0, 5))
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(search_frame, textvariable=self.search_var)
        self.search_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 5))
        self.search_entry.bind('<KeyRelease>', self.on_search)
        
        ttk.Button(search_frame, text="Limpar", 
                  command=self.clear_search).grid(row=0, column=2)
        
        # Treeview para exibir dados XML
        tree_frame = ttk.Frame(main_frame)
        tree_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))
        tree_frame.columnconfigure(0, weight=1)
        tree_frame.rowconfigure(0, weight=1)
        
        self.tree = ttk.Treeview(tree_frame, show='tree headings')
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        v_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.tree.configure(yscrollcommand=v_scrollbar.set)
        
        h_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        h_scrollbar.grid(row=1, column=0, sticky=(tk.W, tk.E))
        self.tree.configure(xscrollcommand=h_scrollbar.set)
        
        # Frame de informações
        info_frame = ttk.LabelFrame(main_frame, text="Informações do Elemento", padding="5")
        info_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        info_frame.columnconfigure(0, weight=1)
        
        self.info_text = tk.Text(info_frame, height=6, wrap=tk.WORD)
        self.info_text.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        info_scrollbar = ttk.Scrollbar(info_frame, orient=tk.VERTICAL, command=self.info_text.yview)
        info_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.info_text.configure(yscrollcommand=info_scrollbar.set)
        
        # Bind para seleção no tree
        self.tree.bind('<<TreeviewSelect>>', self.on_tree_select)
    
    def load_xml_file(self):
        file_path = filedialog.askopenfilename(
            title="Selecionar arquivo XML",
            filetypes=[("Arquivos XML", "*.xml"), ("Todos os arquivos", "*.*")]
        )
        
        if file_path:
            try:
                tree = ET.parse(file_path)
                self.xml_data = tree.getroot()
                self.populate_tree()
                messagebox.showinfo("Sucesso", "Arquivo XML carregado com sucesso!")
            except ET.ParseError as e:
                messagebox.showerror("Erro", f"Erro ao analisar XML: {str(e)}")
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao carregar arquivo: {str(e)}")
    
    def populate_tree(self):
        # Limpar tree existente
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        if self.xml_data is not None:
            # Configurar colunas
            self.tree['columns'] = ('value', 'attributes')
            self.tree.heading('#0', text='Elemento')
            self.tree.heading('value', text='Valor')
            self.tree.heading('attributes', text='Atributos')
            
            self.tree.column('#0', width=300)
            self.tree.column('value', width=300)
            self.tree.column('attributes', width=300)
            
            # Adicionar elementos
            self.add_element_to_tree('', self.xml_data)
            
            # Expandir primeiro nível
            for child in self.tree.get_children():
                self.tree.item(child, open=True)
    
    def add_element_to_tree(self, parent, element):
        # Preparar texto do valor
        text_content = element.text.strip() if element.text else ""
        
        # Preparar atributos
        attrs_text = ", ".join([f"{k}={v}" for k, v in element.attrib.items()]) if element.attrib else ""
        
        # Inserir elemento
        item_id = self.tree.insert(parent, 'end', 
                                  text=element.tag,
                                  values=(text_content, attrs_text))
        
        # Adicionar filhos
        for child in element:
            self.add_element_to_tree(item_id, child)
        
        return item_id
    
    def on_search(self, event=None):
        search_term = self.search_var.get().lower()
        
        if not search_term:
            self.populate_tree()
            return
        
        # Limpar tree
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        if self.xml_data is not None:
            # Configurar colunas
            self.tree['columns'] = ('value', 'attributes')
            self.tree.heading('#0', text='Elemento')
            self.tree.heading('value', text='Valor')
            self.tree.heading('attributes', text='Atributos')
            
            # Buscar e adicionar elementos que correspondem
            self.search_and_add_elements('', self.xml_data, search_term)
    
    def search_and_add_elements(self, parent, element, search_term):
        # Verificar se o elemento corresponde à busca
        matches = (
            search_term in element.tag.lower() or
            (element.text and search_term in element.text.lower()) or
            any(search_term in str(v).lower() for v in element.attrib.values())
        )
        
        if matches:
            # Adicionar elemento correspondente
            text_content = element.text.strip() if element.text else ""
            attrs_text = ", ".join([f"{k}={v}" for k, v in element.attrib.items()]) if element.attrib else ""
            
            item_id = self.tree.insert(parent, 'end',
                                      text=element.tag,
                                      values=(text_content, attrs_text))
            
            # Adicionar todos os filhos do elemento correspondente
            for child in element:
                self.add_element_to_tree(item_id, child)
            
            return item_id
        else:
            # Buscar nos filhos
            for child in element:
                self.search_and_add_elements(parent, child, search_term)
    
    def clear_search(self):
        self.search_var.set("")
        self.populate_tree()
    
    def on_tree_select(self, event):
        selection = self.tree.selection()
        if selection:
            item = selection[0]
            
            # Obter informações do item
            item_text = self.tree.item(item, 'text')
            item_values = self.tree.item(item, 'values')
            
            # Mostrar informações completas
            info = f"=== ELEMENTO SELECIONADO ===\n"
            info += f"Nome: {item_text}\n"
            
            if item_values[0]:  # Valor
                info += f"Valor: {item_values[0]}\n"
            
            if item_values[1]:  # Atributos
                info += f"Atributos: {item_values[1]}\n"
            
            # Obter todos os filhos recursivamente
            children = self.tree.get_children(item)
            info += f"\nNúmero de filhos diretos: {len(children)}\n"
            
            if children:
                info += "\n=== ESTRUTURA COMPLETA ===\n"
                info += self.get_element_hierarchy(item, 0)
            
            self.info_text.delete(1.0, tk.END)
            self.info_text.insert(1.0, info)
    
    def get_element_hierarchy(self, item, level):
        """Retorna a hierarquia completa de um elemento e seus filhos"""
        indent = "  " * level
        item_text = self.tree.item(item, 'text')
        item_values = self.tree.item(item, 'values')
        
        # Informações do elemento atual
        hierarchy = f"{indent}├─ {item_text}"
        
        if item_values[0]:  # Valor
            hierarchy += f" = '{item_values[0]}'"
        
        if item_values[1]:  # Atributos
            hierarchy += f" [{item_values[1]}]"
        
        hierarchy += "\n"
        
        # Processar filhos recursivamente
        children = self.tree.get_children(item)
        for i, child in enumerate(children):
            is_last = i == len(children) - 1
            child_hierarchy = self.get_element_hierarchy(child, level + 1)
            
            # Ajustar o símbolo para o último filho
            if is_last and level > 0:
                child_hierarchy = child_hierarchy.replace("├─", "└─", 1)
            
            hierarchy += child_hierarchy
        
        return hierarchy

def main():
    root = tk.Tk()
    app = XMLViewer(root)
    root.mainloop()

if __name__ == "__main__":
    main()