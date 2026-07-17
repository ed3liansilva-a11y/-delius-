import time
import pyautogui
import sys

def cafeinado(intervalo=60):
    """
    Mantém o computador ativo simulando o pressionamento da tecla 'shift'.
    
    Args:
        intervalo (int): Tempo em segundos entre cada simulação.
    """
    print(f"Iniciando script 'cafeinado'...")
    print(f"Pressionando a tecla 'shift' a cada {intervalo} segundos.")
    print("Pressione Ctrl+C para interromper.")
    
    try:
        while True:
            # Simula o pressionamento da tecla shift
            pyautogui.press('shift')
            
            # Opcional: Pequeno movimento do mouse para reforçar a atividade
            # pyautogui.moveRel(1, 0)
            # pyautogui.moveRel(-1, 0)
            
            # Aguarda o intervalo definido
            time.sleep(intervalo)
    except KeyboardInterrupt:
        print("\nScript 'cafeinado' interrompido pelo usuário.")
        sys.exit()

if __name__ == "__main__":
    # Define o intervalo padrão de 60 segundos ou usa o argumento se fornecido
    intervalo_segundos = 60
    if len(sys.argv) > 1:
        try:
            intervalo_segundos = int(sys.argv[1])
        except ValueError:
            print("Aviso: Argumento inválido. Usando o intervalo padrão de 60 segundos.")
            
    cafeinado(intervalo_segundos)
