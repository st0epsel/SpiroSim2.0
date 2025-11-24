#Module importieren
from tkinter import messagebox, ttk, filedialog,Toplevel,Tk,Label,Entry,W,END,PhotoImage,Button
from tkinter.colorchooser import askcolor
import math as m
import pygame
import time
import serial
import os.path

#Funktionen definieren    

#Funktion, die zufaellige Werte findet.
def find_values():
    #Wertge generieren
    def generate_values():
        Wiederholungen = eingabe_Wiederholungen.get()
        genauigkeit = eingabe_Genauigkeit.get()
        for u in [Wiederholungen,genauigkeit]:
            for i in u:
                if i not in ["1","2","3","4","5","6","7","8","9","0"]:
                    messagebox.showinfo("Achtung","Nur ganze Zahlen zwischen 1 und 100 eingeben")

        #Ausrechnen wie schnell die Motoren drehen sollen.
        faktor = 80/(int(genauigkeit)+10)
        Gesch_A = (int(genauigkeit)+10) * faktor
        Gesch_B = (int(genauigkeit)+11) * faktor
        Gesch_C = (1/int(Wiederholungen)) * faktor
        
        Dauer = (1/Gesch_C*360)
        
        #Widgets aufsetzen
        eingabe_geschw_plattform1.delete(0, END)
        eingabe_geschw_plattform2.delete(0, END)
        eingabe_geschw_teller.delete(0, END)
        eingabe_duration.delete(0, END)
        
        #Geschwindigkeiten in die Eingabefenster uebertragen.
        eingabe_geschw_plattform1.insert(END,Gesch_A)
        eingabe_geschw_plattform2.insert(END,Gesch_B)
        eingabe_geschw_teller.insert(END,Gesch_C)
        eingabe_duration.insert(END,round(Dauer))
        
        #Fenster wieder schliessen
        Top.destroy()
        
    Top = Toplevel()
    Label_Genauigkeit = Label(Top,text="Genauigkeit: ")
    Label_Genauigkeit.grid(row=2,column=1,padx=4,pady=4)
    Label_Wiederholungen = Label(Top,text="Wiederholungen: ")
    Label_Wiederholungen.grid(row=3,column=1,padx=4,pady=4)
    
    #Widgets erstellen
    eingabe_Genauigkeit = Entry(Top)
    eingabe_Wiederholungen = Entry(Top)
    eingabe_Genauigkeit.grid(row=2,column=2,padx=4,pady=4)
    eingabe_Wiederholungen.grid(row=3,column=2,padx=4,pady=4)
    
    #Standartwerte einfuellen
    eingabe_Genauigkeit.insert(END,'50')
    eingabe_Wiederholungen.insert(END,'5')
    
    generate_button = Button(Top,text="Uebertragen",command=lambda:generate_values()).grid(row=5,column=1,padx=4,pady=4)
    
#Informiert den Nutzer, dass er wichtige Einstellungen im Textfile _Spirograph_Data.txt vornehmen kann.
def open_settings_file(): 
    #Neues Einstellungsfile mit Stansartparametern erstellen , falls keines existiert.
    pathname = "."+chr(92)+"_Spirograph_Data.txt"
    if not os.path.isfile(pathname):
        settings_file = open(pathname,'a+')
        settings_text = ["Spirograph Einstellungen\n","\n","Spirograph Port = COM10\n","\n","gearing_Motor1 = 0.16","\n","gearing_Motor2 = 0.16","\n","gearing_Motor3 = 0.0533333333333333\n","(Anzahl Zaehne des Dreh-/Zeichentellers geteilt durch Zaehne des Zahnrads)\n","\n","steps_per_rev_Motor1 = 800\n","steps_per_rev_Motor2 = 800\n","steps_per_rev_Motor3 = 3200\n","\n","window_height = 600\n","(bezieht sich nur auf die Fensterhoehe der Spirographenkurve)\n","\n","zoom = 1.5"]
        for i in settings_text:
            settings_file.write(i) 
    
    # Aus dem Dokument alle Linien in die Variable lines importieren
    pathname = "."+chr(92)+"_Spirograph_Data.txt"
    settings_file = open(pathname,'r')
    lines = settings_file.readlines()
    global updates_per_frame
    
    global spirograph_port
    
    global gearing_Motor1
    global gearing_Motor2
    global gearing_Motor3
    
    global steps_per_rev_Motor1
    global steps_per_rev_Motor2
    global steps_per_rev_Motor3
    
    global window_height   
    
    #Nach Werten suchen
    for line in lines:
        line = line.rstrip()
            
        if "gearing_Motor1" in line:
            for o in range(len(line)):
                if line[o] == "=":
                    break
                
            gearing_Motor1 = float(line[o+2:])
        
        elif "gearing_Motor2" in line:
            for o in range(len(line)):
                if line[o] == "=":
                    break
                
            gearing_Motor2 = float(line[o+2:]) 
            
        elif "gearing_Motor3" in line:
            for o in range(len(line)):
                if line[o] == "=":
                    break
                
            gearing_Motor3 = float(line[o+2:])   
            
        elif "steps_per_rev_Motor1" in line:
            for o in range(len(line)):
                if line[o] == "=":
                    break
                
            steps_per_rev_Motor1 = int(line[o+2:])
            
        elif "steps_per_rev_Motor2" in line:
            for o in range(len(line)):
                if line[o] == "=":
                    break
                
            steps_per_rev_Motor2 = int(line[o+2:])      
            
        elif "window_height" in line:
            for o in range(len(line)):
                if line[o] == "=":
                    break
                
            window_height = int(line[o+2:])
            
        elif "steps_per_rev_Motor3" in line:
            for o in range(len(line)):
                if line[o] == "=":
                    break
                
            steps_per_rev_Motor3 = int(line[o+2:]) 
            
        elif "Spirograph Port" in line:
            for o in range(len(line)):
                if line[o] == "=":
                    break
                
            spirograph_port = line[o+2:]

#aktualisiert die Einstellungen und informiert den Nutzer
def settings():
    messagebox.showinfo("Information","Alle Werte koennen sie im File '_Spirograph_Data' im Programmordner aendern. Falls etwas nicht so funktionniert, wie es sollte, loeschen sie das File '_Spirograph_Data'. Das Programm wird ein neues File erstellen, welches die noetigen Werte enthaellt. ")
    open_settings_file()

#Errechnet die fuer den Arduino noetigen Werte und schickt sie ueber den vom benutzer gewaehlten COM-Port
def export_to_spirograph():
    if not check_input():
        return    
    
    #Werte vom Benutzer einlesen
    geschw_Motor1 = float(eingabe_geschw_plattform1.get())
    geschw_Motor2 = float(eingabe_geschw_plattform2.get())
    geschw_Motor3 = float(eingabe_geschw_teller.get())
    
    global spirograph_port
    
    #Pruefen, ob auf dem angegebenen Port ein Geraet verfuegbar ist.
    arduino_available = False
    COM_ports = list(serial.tools.list_ports.comports())
    for i in COM_ports:
        if spirograph_port in i:
            arduino_available = True
    if not arduino_available:
        messagebox.showinfo("Achtung!!","Kein Arduino auf dem Angegebenen COM-Port")
        return
    
    global gearing_Motor1
    global gearing_Motor2
    global gearing_Motor3
    
    global steps_per_rev_Motor1
    global steps_per_rev_Motor2
    global steps_per_rev_Motor3
    
    directions = ""
    
    #Fuer alle drei Motoren Richtungen in je ein Byte Packen in Form von 0 und 1
    for i in [geschw_Motor1,geschw_Motor2,geschw_Motor3]:
        if i < 0:
            directions = directions + "0"
        else:
            directions = directions + "1"
    
    #Alle Geschwindigkeiten positiv machen, damits kein Durcheinander gibt.
    if geschw_Motor1<0:
        geschw_Motor1 = geschw_Motor1*-1
    if geschw_Motor2<0:
        geschw_Motor2 = geschw_Motor2*-1
    if geschw_Motor3<0:
        geschw_Motor3 = geschw_Motor3*-1   
    
    #Schrittintervalle ausrechnen
    step_intervall_Motor1 = 1/(((geschw_Motor1/360)*steps_per_rev_Motor1)/gearing_Motor1)
    step_intervall_Motor2 = 1/(((geschw_Motor2/360)*steps_per_rev_Motor2)/gearing_Motor2)
    step_intervall_Motor3 = 1/(((geschw_Motor3/360)*steps_per_rev_Motor3)/gearing_Motor3)
    
    #Motorintervalle auf 8 Stellen kuerzen, sodass sie auf 10 Pikosekunden genau und immer 8 Zeichen lang sind
    int_Motor1_toard = str(round(step_intervall_Motor1*1000000000000))
    while len(int_Motor1_toard)!=11:
        if len(int_Motor1_toard) < 11:
            int_Motor1_toard = "0" + int_Motor1_toard
        else:
            messagebox.showinfo("Achtung!!","Motor 1 dreht zu langsam, bitte ueberpruefen sie die Geschwindigkeit und ob die Stepper Driver auf der richtigen Microstep-Stufe eingestellt sind")
            return()
   
    int_Motor2_toard = str(round(step_intervall_Motor2*1000000000000))
    while len(int_Motor2_toard)!=11:
        if len(int_Motor2_toard) < 11:
            int_Motor2_toard = "0" + int_Motor2_toard
        else:
            messagebox.showinfo("Achtung!!","Motor 2 dreht zu langsam, bitte ueberpruefen sie die Geschwindigkeit und ob die Stepper Driver auf der richtigen Microstep-Stufe eingestellt sind")
            return()
   
    int_Motor3_toard = str(round(step_intervall_Motor3*1000000000000))
    while len(int_Motor3_toard)!=11:
        if len(int_Motor3_toard) < 11:
            int_Motor3_toard = "0" + int_Motor3_toard
        else:
            messagebox.showinfo("Achtung!!","Motor 3 dreht zu langsam, bitte ueberpruefen sie die Geschwindigkeit und ob die Stepper Driver auf der richtigen Microstep-Stufe eingestellt sind")
            return()
    
    #Motorgeschwindigkeiten in ein Bytearray packen, welches zum Arduino geschickt wird (Zahlen fuer Integer zu gross -> einfacher zu senden)
    elements = []
    Motor_speeds = int_Motor1_toard+int_Motor2_toard+int_Motor3_toard+directions
    for i in Motor_speeds:
        elements.append(ord(i))
    values = bytearray(elements)
    
    #Serielle Kommunikation mit dem Arduino auf dem COM-Port eroeffnen
    ser = serial.Serial(spirograph_port,baudrate=9600, timeout=1)
    time.sleep(3)
    
    #Werte an den Arduino schicken, danach warten, um sichere Uebermittlung sicherzustellen
    ser.write(values) 
    
    print(ser.readline())
    
    #Zeit geben, dass sicher alle Werte verschickt werden
    time.sleep(1)
    
    #Serielle Kommunikation beenden
    ser.close
    
#Fragt vom Benutzer eine Farbe fuer die Linie
def choose_line_color_button():
    #Fenster oeffnen mit der Farbeingabe 
    color = askcolor()
    
    #Farbe, sofern eine eingegeben wurde, abspeichern
    if color[1] != None:
        hexcolor = color[1].lstrip('#')
        global color_of_curve
        color_of_curve = (tuple(int(hexcolor[i:i+2], 16) for i in (0, 2, 4)))
        return
    else:
        return
    
#Fragt vom Benutzer eine Hintergrundfarbe 
def choose_background_color_button():
    #Fenster oeffnen mit der Farbeingabe 
    color = askcolor()
    
    #Farbe, sofern eine eingegeben wurde, abspeichern
    if color[1] != None:
        hexcolor = color[1].lstrip('#')
        global background_color
        background_color = (tuple(int(hexcolor[i:i+2], 16) for i in (0, 2, 4)))
        return
    else:
        return
    
#Ueberprueft die vom Benutzer eingegebenen Werte auf Fehler, die dem Programm schaden koennten.
def check_input(): 
    for eingabe in [eingabe_a.get(),eingabe_b.get(),eingabe_d.get(),eingabe_e.get(),eingabe_r1.get(),eingabe_r2.get(),eingabe_N.get(),eingabe_geschw_plattform1.get(),eingabe_geschw_plattform2.get(),eingabe_geschw_teller.get(), eingabe_duration.get(), eingabe_dots_per_second.get(), eingabe_width_of_line.get(), eingabe_Simulationsgeschwindigkeit.get(),eingabe_Simulaitonszoom.get()]:
        #Auf leere Eingaben ueberpruefen
        if eingabe == "":
            messagebox.showinfo("Achtung!!","Bitte keine Felder leerlassen")
            return False
        if eingabe == ".":
            messagebox.showinfo("Achtung!!","Bitte keine Felder leerlassen")
            return False        
        if eingabe == "-":
            messagebox.showinfo("Achtung!!","Bitte keine Felder leerlassen")
            return False    
    
        #Pruefen, ob die Eingaben nur Zahlen, einen Punkt oder ein Minuszeichen enthaelt
        for letter in eingabe:
            if str(letter) not in ["0","1","2","3","4","5","6","7","8","9",".","-"]:
                messagebox.showinfo("Achtung!!","Bitte geben sie nur Zahlen von 0 bis 9, einem Punkt oder einem Minuszeichen ein.")
                return False
            
    #Schauen, dass nur positive Werte eingegeben werden koennen. (Bei Laengen im Spirograph)
    for eingabe in [eingabe_a.get(),eingabe_b.get(),eingabe_d.get(),eingabe_e.get(),eingabe_r1.get(),eingabe_r2.get(),eingabe_N.get(),eingabe_Simulaitonszoom.get()]:
        for letter in eingabe.rstrip():
            if str(letter) not in ["0","1","2","3","4","5","6","7","8","9","."]:
                messagebox.showinfo("Achtung!!","Geben sie bitte nur Zahlen und einen Punkt als Zeichen ein.")
                return(False)      
    
    #Pruefen, dass nur ganze positive Zahlen eingegeben werden koennen. 
    for eingabe in [eingabe_duration.get(), eingabe_dots_per_second.get(), eingabe_width_of_line.get(), eingabe_Simulationsgeschwindigkeit.get()]:
        for letter in eingabe.rstrip():
            if str(letter) not in ["0","1","2","3","4","5","6","7","8","9"]:
                messagebox.showinfo("Achtung!!","Bitte geben sie nur Ziffern von 0 bis 9 ein")
                return(False)
    
    return(True)
    
#Speichert die Punkteliste am Pfadnamen ab 
def save_punkteliste_to_png(pathname, seitenlaenge, punkteliste, color_of_curve, background_color, strichbreite): #unnoetig, weil nur im zusammenhang mit save_punkteliste_to_png_ funktionnirend.
    
    #Ermittelt den groessten Wert in der gegebenen Punkteliste in x- oder y-Richtung
    biggest_one = 0
    for point in punkteliste:
        xkoor = point[0]**2
        ykoor = point[1]**2
        if xkoor > biggest_one**2:
            biggest_one = point[0]
        if ykoor > biggest_one**2:
            biggest_one = point[1]
    
    #Mithilfe der Seitenlaenge den Zoom fuer das Bild ausrechnen (Wert, mit dem die Rohwerte multipliziert werden)
    xplus = seitenlaenge/2
    yplus = seitenlaenge/2
    zoom = m.sqrt((((seitenlaenge/2)*0.95)/biggest_one)**2)
    
    #Alle Punkte umrechnen fuer Darstellung im Fenster
    punkteliste_to_display = []
    for punkt in punkteliste:
        punkteliste_to_display.append([(punkt[0]*zoom+xplus), (punkt[1]*zoom+yplus)])   
    
    #Extrafenster mit allen Bildpunkten oeffnen
    pygame.init()
    win = pygame.display.set_mode((seitenlaenge,seitenlaenge))
    pygame.display.set_caption("Speichern...")
    win.fill(background_color)
    pygame.draw.lines(win, color_of_curve, False, punkteliste_to_display, strichbreite)        
    #Bild am angegebenen Pfad speichern.
    pygame.image.save(win, pathname)
    
    pygame.quit()
    
#Speichert gegebene Punkteliste als PNG im gewuenschten directory ab
def save_punkteliste_to_png_():
    #Eingabewerte pruefen
    if not check_input():
        return()
    
    #Pruefen, ob die Werte nicht unmoeglich sind
    if not is_valid_value(float(eingabe_a.get()),float(eingabe_b.get()),float(eingabe_d.get()),float(eingabe_e.get()),float(eingabe_N.get()),float(eingabe_r1.get()),float(eingabe_r2.get())):
        messagebox.showinfo("Achtung!!","Bitte ueberpruefen sie Ihre Werte.")
        return()
    
    #Werte vom Spirographenfenster importieren 
    a = float(eingabe_a.get())
    b = float(eingabe_b.get())
    o = float(eingabe_o.get())
    d = float(eingabe_d.get())
    e = float(eingabe_e.get())
    r1 = float(eingabe_r1.get())
    r2 = float(eingabe_r2.get())
    N = float(eingabe_N.get())
    pointspersecond = int(eingabe_dots_per_second.get())
    tstop = int(eingabe_duration.get())
    
    geschw_plattform1 = float(eingabe_geschw_plattform1.get())
    geschw_plattform2 = float(eingabe_geschw_plattform2.get())
    geschw_teller = float(eingabe_geschw_teller.get())
    strichbreite = int(eingabe_width_of_line.get())
     
    seitenlaenge = ""
    resolution = eingabe_resolution.get()
    for i in range(5):
        seitenlaenge = seitenlaenge + resolution[i]
    seitenlaenge = int(seitenlaenge.strip())
    
    #Speicherort ermitteln. Dazu wird Dialofenster geoeffnet, wenn ein Speicherort angegeben wird, in pathname speichern
    pathname = filedialog.asksaveasfilename(initialdir = "/",title = "Select file",filetypes = (("png files","*.png"),("all files","*.*")))
    if pathname == "":
        return()
    if ".png" not in pathname:
        pathname = pathname + ".png"

    punkteliste = get_punkteliste(a,b,o,d,e,r1,r2,N,tstop,pointspersecond,geschw_plattform1,geschw_plattform2,geschw_teller)
    
    save_punkteliste_to_png(pathname, seitenlaenge, punkteliste, color_of_curve, background_color, strichbreite)
    return()

#Zeigt die Kurve des Spirographen in einem separaten Pygame-Window
def show_punkteliste_button():
    if not check_input():
        return()
    
    #Werte pruefen
    if not is_valid_value(float(eingabe_a.get()),float(eingabe_b.get()),float(eingabe_d.get()),float(eingabe_e.get()),float(eingabe_N.get()),float(eingabe_r1.get()),float(eingabe_r2.get())):
        messagebox.showinfo("Achtung!!","Werte sind NICHT in Ordnung")
        return()
    
    #Werte festlegen, die zu den Spirographenpunkten dazugerechnet werden muessen, weil sonst das Bild nicht in der Mitte dargestellt wird.
    xplus = window_height/2
    yplus = window_height/2
    
    biggest_one = 0

    #Werte einlesen
    a = float(eingabe_a.get())
    b = float(eingabe_b.get())
    o = float(eingabe_o.get())
    d = float(eingabe_d.get())
    e = float(eingabe_e.get())
    r1 = float(eingabe_r1.get())
    r2 = float(eingabe_r2.get())
    N = float(eingabe_N.get())
    pointspersecond = float(eingabe_dots_per_second.get())
    tstop = int(eingabe_duration.get())
    geschw_plattform1 = float(eingabe_geschw_plattform1.get())
    geschw_plattform2 = float(eingabe_geschw_plattform2.get())
    geschw_teller = float(eingabe_geschw_teller.get())
    
    #Darzustellende Punkte ausrechnen und so hochrechnen, dass sie im Fenster in der richtigen Groesse dargestellt werden (Zoom ermitteln)
    punkteliste =  get_punkteliste(a, b, o, d, e, r1, r2, N, tstop, pointspersecond, geschw_plattform1 ,geschw_plattform2 ,geschw_teller)
    for point in punkteliste:
        xkoor = point[0]**2
        ykoor = point[1]**2
        if xkoor > biggest_one**2:
            biggest_one = point[0]
        if ykoor > biggest_one**2:
            biggest_one = point[1]
    zoom = m.sqrt(((window_height*0.475)/biggest_one)**2)
    
    punkteliste_to_display = []
    for punkt in punkteliste:
        punkteliste_to_display.append([(punkt[0]*zoom+xplus), (punkt[1] *zoom+yplus)])
    
    #Fenster erstellen und Kurve zeichnen
    win = pygame.display.set_mode((window_height,window_height))
    pygame.display.set_caption("SpiroSim Spirographenkurve")
    #global window_icon
    #pygame.display.set_icon(window_icon)    
    global background_color
    win.fill(background_color)
    global color_of_curve
    pygame.draw.lines(win, color_of_curve, False, punkteliste_to_display, 1)
    run = True
    pygame.init()
    
    #Pruefen, ob der Benutzer das Fenster wieder schliessen moechte
    while run:
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False  
        time.sleep(0.05)
        pygame.display.update()
    pygame.quit()
    
# Errechnet mithilfe der Funktion vxyPunktC die gesamte Punkteliste
def get_punkteliste(a, b, o, d, e, r1,r2, N, tStop, punkteproSekunde, geschw_plattform1 ,geschw_plattform2 ,geschw_teller):
    Abtastpunkte = calc_Abtastpunkte(tStop, punkteproSekunde)
    punkteliste = []
    
    #Punkte berecnen
    for Zeitpunkt in Abtastpunkte:
        alpha = geschw_plattform1 * Zeitpunkt
        beta = geschw_plattform2 * Zeitpunkt
        zeta = geschw_teller * Zeitpunkt
    
        punkteliste.append(xyPunktC(a,b,o,d,e,r1,r2,N,alpha,beta,zeta))
    return(punkteliste)

#Berechnet Koordinaten von Punkt C, gibt eine Liste mit den x und y Koordinaten zurueck
def xyPunktC(a,b,o,d,e,r1,r2,N,alpha,beta,zeta):
    #Berechnen nach Simulationstheorie
    if eingabe_verlaengern.get() == "d":
        elongate_de = True 
        e1 = e
        psid = m.degrees(m.atan(2.3/d))
        d1 = m.cos(m.radians(psid))*d
    else:
        elongate_de = False
        d1 = d
        psie = m.degrees(m.atan(2.3/e))
        e1 = m.cos(m.radians(psie))*e
    
    xR1 = r1 * m.cos(m.radians(zeta + 180))
    yR1 = r1 * m.sin(m.radians(zeta + 180))
    xR2 = r2 * m.cos(m.radians(N + zeta + 180))
    yR2 = r2 * m.sin(m.radians(N + zeta + 180))
    
    xA = xR1 + a * m.cos(m.radians(alpha + zeta))
    yA = yR1 + a * m.sin(m.radians(alpha + zeta))
    xB = xR2 + b * m.cos(m.radians(beta + N + zeta))
    yB = yR2 + b * m.sin(m.radians(beta + N + zeta))
    
    c = m.sqrt((yB-yA)**2 + (xA-xB)**2)
    
    if elongate_de:
        gamma = m.degrees(m.atan((yB-yA)/(xB-xA))) + m.degrees(m.acos((d1**2 + c**2 - e1**2)/(2 * d1 * c)))
        if xA > xB:
            gamma -= 180
        
        xX = xA + m.cos(m.radians(gamma+psid)) * (d+o)
        yX = yA + m.sin(m.radians(gamma+psid)) * (d+o)
    
    else:
        gamma = m.degrees(m.atan((yB-yA)/(xB-xA))) - m.degrees(m.acos((e1**2 + c**2 - d1**2)/(2 * e1 * c)))
        if xB > xA:
            gamma -= 180  
        xX = xB + m.cos(m.radians(gamma-psie)) * (e+o)
        yX = yB + m.sin(m.radians(gamma-psie)) * (e+o)              
    
    xyX = [xX,yX]
    return xyX

#Gibt eine Liste mit Zeitpunkten zurueck, vom Startpunkt zum Endpunkt jeweils im Abstand 1/pointspersecond
def calc_Abtastpunkte(tStop,punkteproSekunde): 
    Schrittgroesse = 1 / punkteproSekunde
    Laufvariabel = 0
    Abtastpunkte = []
    #Alle Abtastpunkte in der Liste abspeichern. 
    while Laufvariabel <= tStop:
        Abtastpunkte.append(Laufvariabel)
        Laufvariabel += Schrittgroesse
    return Abtastpunkte

#Prueft von Nutzer eingegebene Werte und gibt eine Meldung zurueck.
def check_values_button(): 
    if not check_input():
        return()
    
    #Werte einlesen
    a = float(eingabe_a.get())
    b = float(eingabe_b.get())
    d = float(eingabe_d.get())
    e = float(eingabe_e.get())
    r1 = float(eingabe_r1.get())
    r2 = float(eingabe_r2.get())
    N = float(eingabe_N.get())
    
    #Dem Benutzer eine Rueckmeldung geben
    if is_valid_value(a,b,d,e,N,r1,r2):
        messagebox.showinfo("Information", "Werte sind in Ordnung")
    elif not is_valid_value(a,b,d,e,N,r1,r2):
        messagebox.showwarning("Achtung!","Werte sind NICHT in Ordnung")
    
#Prueft, ob gegebene Werte funktionieren oder nicht
def is_valid_value(a,b,d,e,N,r1,r2): 
    
    lr1r2 = m.sqrt((r1**2)+(r2**2)-(2*r1*r2*m.cos(m.radians(N))))
    dif_ed = m.sqrt((d-e)**2)
    if (a+b+lr1r2) > (d+e):
        return False
    elif dif_ed > (lr1r2 - (a+b)):
        return False    
    elif lr1r2 < (a+b):
        return False
    else:
        return True

#Simuliert Spirographenkurve in separaten pygame-Window
def simulate_spirograph_button():
    if not check_input():
        return
    
    #Alle Werte vom Fenster erhalten
    a = float(eingabe_a.get())
    b = float(eingabe_b.get())
    o = float(eingabe_o.get())
    d = float(eingabe_d.get())
    e = float(eingabe_e.get())
    r1 = float(eingabe_r1.get())
    r2 = float(eingabe_r2.get())
    N = float(eingabe_N.get())
    pointspersecond = float(eingabe_dots_per_second.get())
    tstop = int(eingabe_duration.get())
    geschw_plattform1 = float(eingabe_geschw_plattform1.get())
    geschw_plattform2 = float(eingabe_geschw_plattform2.get())
    geschw_teller = float(eingabe_geschw_teller.get())
    speedup = int(eingabe_Simulationsgeschwindigkeit.get())
    zoomin = float(eingabe_Simulaitonszoom.get())
    
    #Werte fuer Simulation vorberechnen
    if eingabe_verlaengern.get() == "d":
        elongate_de = True 
        e1 = e
        psid = m.degrees(m.atan(2.3/d))
        d1 = m.cos(m.radians(psid))*d
    else:
        elongate_de = False
        d1 = d
        psie = m.degrees(m.atan(2.3/e))
        e1 = m.cos(m.radians(psie))*e     
    
    #Werte auf Richtigkeit pruefen und falls sie sich nicht eignen, fragen, ob der Benutzer trotzdem fortfahren moechte
    if not is_valid_value(a,b,d,e,N,r1,r2):
        messagebox.showinfo("Achtung","Ihre Werte sind NICHT in Ordnung")
        return        

    #Pruefen, ob eine sinnvolle Simulationsgeschwindigkeit eingegeben wurde
    if int(eingabe_Simulationsgeschwindigkeit.get())==0:
        messagebox.showinfo("Achtung","Keine Simulationsgeschwindigkeit eingegeben")
        return
    
    if float(eingabe_Simulaitonszoom.get())==0:
        messagebox.showinfo("Achtung","Kein Simulationszoom eingegeben")
        return    
    
    #Werte fuer die Positionierung im Koordinatensystem berechnen.
    xplus = m.ceil(window_height/2)
    yplus = m.ceil(window_height/2)
    
    #Farbe der Arme ausrechnen, damit diese immer gut sichtbar sind
    arm_colour_r = 255-background_color[0]
    arm_colour_g = 255-background_color[1]
    arm_colour_b = 255-background_color[2]
    arm_colour = [arm_colour_r,arm_colour_g,arm_colour_b]
    
    #Geeigneten Zoom ermitteln, damit moeglichts viel des Zeichenvorgangs abgebildet werden kann. Dazu wird zuerst aus einem ungenauen Zeichenvorgang der groesste Wert ermittelt
    punkteliste_temp =  get_punkteliste(a, b, o, d, e, r1 ,r2, N, tstop, 1, geschw_plattform1 ,geschw_plattform2 ,geschw_teller) #Punkteprosekunde ist gleich eins, damit es schneller geht.
    biggest_one = 0
    for point in punkteliste_temp:
        xkoor = point[0]**2
        ykoor = point[1]**2
        if xkoor > biggest_one**2:
            biggest_one = point[0]
        if ykoor > biggest_one**2:
            biggest_one = point[1]
    zoom = m.sqrt(((window_height*0.475)/biggest_one)**2)
    
    if r1 < r2:
        biggestradius = r2
    else:
        biggestradius = r1

    if ((zoom*a)+(zoom*biggestradius)) > (window_height/2):
        zoom = (window_height/2)/((a+biggestradius)*0.9)
    elif ((zoom*b)+(zoom*biggestradius)) > (window_height/2):
        zoom = (window_height/2)/((b+biggestradius)*0.9)
    zoom = m.ceil(zoom)*zoomin
    
    #Das Pygame-Fenster und die runntime-Variabeln werden erstellt
    pygame.init()
    win=pygame.display.set_mode((window_height,window_height))
    win.fill(background_color)
    pygame.display.set_caption("SpiroSim Simulation")
    #global window_icon
    #pygame.display.set_icon(window_icon)
    
    Zeitpunkt=0
    punkteliste=[]
    starting_time = time.time()
    last_point_time = time.time()-starting_time
    last_update=time.time()
    run = True
    run_break=True
    view = True
    
    #Hauptschleife fuer die Simulation
    while run:
        #Warten bis der naechste Punkt ausgerechnet werden soll
        while run_break:
            Zeitpunkt = time.time()-starting_time
            if Zeitpunkt>last_point_time+(1/(pointspersecond*speedup)):
                run_break = False
                
        run_break = True
        last_point_time = time.time()-starting_time      
        
        #Pruefen, ob der Timer abgelaufen ist
        if Zeitpunkt*speedup > int(eingabe_duration.get()):
            run=False
            
        #Pruefen, ob der Benutzer das Programm schliessen moechte 
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False 
                view = False
        
        #Alle noetigen Punkte ausrechnen
        alpha = geschw_plattform1 * Zeitpunkt*speedup
        beta = geschw_plattform2 * Zeitpunkt*speedup
        zeta = geschw_teller * Zeitpunkt*speedup
        
        xR1 = r1 * m.cos(m.radians(zeta + 180))
        yR1 = r1 * m.sin(m.radians(zeta + 180))
        
        xR2 = r2 * m.cos(m.radians(N + zeta + 180))
        yR2 = r2 * m.sin(m.radians(N + zeta + 180))
        
        xA = xR1 + a * m.cos(m.radians(alpha + zeta))
        yA = yR1 + a * m.sin(m.radians(alpha + zeta))
        
        xB = xR2 + b * m.cos(m.radians(beta + N + zeta))
        yB = yR2 + b * m.sin(m.radians(beta + N + zeta))
        
        c = m.sqrt((yB-yA)**2 + (xA-xB)**2)
        
        if elongate_de:
            gamma2d = m.degrees(m.atan((yB-yA)/(xB-xA))) + m.degrees(m.acos((d1**2 + c**2 - e1**2)/(2 * d1 * c)))
            if xA > xB:
                gamma2d -= 180  
            xC = xA + m.cos(m.radians(gamma2d)) * (d1)
            yC = yA + m.sin(m.radians(gamma2d)) * (d1) 
            
            xX = xA + m.cos(m.radians(gamma2d+psid)) * (d+o)
            yX = yA + m.sin(m.radians(gamma2d+psid)) * (d+o)
            
            x = xX*zoom + xplus
            y = yX*zoom + yplus

        else:
            gamma2e = m.degrees(m.atan((yA-yB)/(xA-xB))) - m.degrees(m.acos((e1**2 + c**2 - d1**2)/(2 * e1 * c)))
            
            if xB > xA:
                gamma2e -= 180
            
            xC = xB + m.cos(m.radians(gamma2e)) * (e1)
            yC = yB + m.sin(m.radians(gamma2e)) * (e1)
            
            xX = xB + m.cos(m.radians(gamma2e-psie)) * (e+o)
            yX = yB + m.sin(m.radians(gamma2e-psie)) * (e+o)
            
            x = xX*zoom + xplus
            y = yX*zoom + yplus   
        
        punkteliste.append((x,y))
        
        #Pruefen, ob naechstes Bildschirmupdate noetig ist
        if last_update+0.01<time.time():
            #Sicherstellen, dass der Hintergrund des Zeichenbildschirms einheitlich ist und nicht die Linien des letzten Updates enthalten
            win.fill(background_color)
            
            #Sichergehen, dass Punkteliste nicht leer ist
            if len(punkteliste) > 2:
                pygame.draw.lines(win, color_of_curve, False, punkteliste, 1)
                
            #Zeichnet den Kreis, auf dem sich Plattform A ums Zeichenzentrum dreht
            pygame.draw.circle(win, arm_colour, (xplus, yplus), m.ceil(r1*zoom), 1)
            
            #Zeichnet den Kreis, auf dem sich Plattform A ums Zeichenzentrum dreht
            pygame.draw.circle(win, arm_colour, (xplus, yplus), m.ceil(r2*zoom), 1)
            
            #Zeichnet das Drehzentrum der Zeichenplattform 1 und den Kreis, auf dem sich Punkt A bewegt
            pygame.draw.rect(win, arm_colour, (m.ceil(xR1*zoom + xplus), m.ceil(yR1*zoom + yplus), 4, 4))
            pygame.draw.circle(win, arm_colour, (m.ceil((xR1 * zoom) + xplus), m.ceil((yR1 * zoom) + yplus)), m.ceil(a * zoom), 1)
           
            #Zeichnet das Drehzentrum der Zeichenplattform 2 und den Kreis, auf dem sich Punkt B bewegt
            pygame.draw.rect(win, arm_colour, (m.ceil(xR2*zoom + xplus), m.ceil((yR2*zoom) + yplus), 4, 4))
            pygame.draw.circle(win, arm_colour, (m.ceil((xR2 * zoom) + xplus), m.ceil((yR2 * zoom) + yplus)), m.ceil(b * zoom), 1)
            
            #Zeichnet die Linien vom Drehzentrum zu den Zeichentellerzentren
            pygame.draw.line(win, arm_colour, (xplus, yplus), (m.ceil((xR1*zoom) + xplus), m.ceil((yR1*zoom)+yplus)), 1)
            pygame.draw.line(win, arm_colour, (xplus, yplus), (m.ceil((xR2*zoom) + xplus), m.ceil((yR2*zoom)+yplus)), 1)
            
            #Punkte A un d B zeichnen
            pygame.draw.rect(win, arm_colour, (m.ceil(xA*zoom + xplus), m.ceil(yA*zoom + yplus), 4, 4))
            pygame.draw.rect(win, arm_colour, (m.ceil(xB*zoom + xplus), m.ceil(yB*zoom + yplus), 4, 4))
            
            #Linien von den Zeichentellerzentren zu den Zeichenarmgelenken zeichnen
            pygame.draw.line(win, arm_colour, (m.ceil(xA*zoom + xplus), m.ceil(yA*zoom + yplus)), (m.ceil((xR1*zoom) + xplus), m.ceil((yR1*zoom)+yplus)), 1)
            pygame.draw.line(win, arm_colour, (m.ceil(xB*zoom + xplus), m.ceil(yB*zoom + yplus)), (m.ceil((xR2*zoom) + xplus), m.ceil((yR2*zoom)+yplus)), 1)
            
            #Punkt C zeichnen (Gelenk)
            pygame.draw.circle(win, arm_colour, (m.ceil((xC * zoom) + xplus), m.ceil((yC * zoom) + yplus)), 1, 0) 
            
            if elongate_de:
                #Zeichnet die Zeichenarme
                pygame.draw.line(win, arm_colour, (m.ceil(xB*zoom + xplus), m.ceil(yB*zoom + yplus)), (m.ceil((xC*zoom) + xplus), m.ceil((yC*zoom)+yplus)), 1)
                pygame.draw.line(win, arm_colour, (m.ceil(xA*zoom + xplus), m.ceil(yA*zoom + yplus)), (m.ceil((xX*zoom) + xplus), m.ceil((yX*zoom)+yplus)), 1)
            
            else:
                #Zeichnet die Zeichenarme
                pygame.draw.line(win, arm_colour, (m.ceil(xA*zoom + xplus), m.ceil(yA*zoom + yplus)), (m.ceil((xC*zoom) + xplus), m.ceil((yC*zoom)+yplus)), 1)
                pygame.draw.line(win, arm_colour, (m.ceil(xB*zoom + xplus), m.ceil(yB*zoom + yplus)), (m.ceil((xX*zoom) + xplus), m.ceil((yX*zoom)+yplus)), 1)
            
            #Zeichnet den Zeichenpunkt X
            pygame.draw.circle(win, arm_colour, (m.ceil((xX * zoom) + xplus), m.ceil((yX * zoom) + yplus)), 1, 0)            
            
            pygame.display.update()
            last_update = time.time()
            
    #Nach anhalten der Simulation pruefen, ob der Benutzer das Fenster schliessen moechte    
    while view:    
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                view = False         
        time.sleep(0.05)
        
    pygame.quit()
    return()

#Globale Variabeln definieren
open_settings_file()
elongate_de = False
background_color = (255,255,255)
color_of_curve = (0,0,0)


#Fenster initialisieren
haupt_fenster = Tk()
haupt_fenster.title("SpiroSim")
haupt_fenster.configure(background = "white")

#Labels einrichten
Label(haupt_fenster, text="Tellerradius 1 (a): ").grid(row=1, column=0,sticky=W,padx = 4, pady=4)
Label(haupt_fenster, text="Tellerradius 2 (b): ").grid(row=2, column=0,sticky=W,padx = 4,pady=4)
Label(haupt_fenster, text="Armverlaengerung (c): ").grid(row=4, column=0,sticky=W,padx = 4,pady=4)
Label(haupt_fenster, text="Zeichenarm 1 (d): ").grid(row=5, column=0,sticky=W,padx = 4,pady=4)
Label(haupt_fenster, text="Zeichenarm 2 (e): ").grid(row=6, column=0,sticky=W,padx = 4,pady=4)
Label(haupt_fenster, text="Radius Drehteller 1: ").grid(row=7, column=0,sticky=W,padx = 4,pady=4)
Label(haupt_fenster, text="Radius Drehteller 2: ").grid(row=8, column=0,sticky=W,padx = 4,pady=4)
Label(haupt_fenster, text="Zwischenwinkel (N): ").grid(row=9, column=0,sticky=W,padx = 4,pady=4)
Label(haupt_fenster, text="Verlaengerter Arm:").grid(row=3,column=0,sticky=W,padx=4,pady=4)

Label(haupt_fenster, text="Geschwindigkeit Drehteller 1:").grid(row=3,column=2,sticky=W,padx=4,pady=4)
Label(haupt_fenster, text="Geschwindigkeit Drehteller 2:").grid(row=4,column=2,sticky=W,padx=4,pady=4)
Label(haupt_fenster, text="Geschwindigkeit Zeichenteller:").grid(row=5,column=2,sticky=W,padx=4,pady=4)
Label(haupt_fenster, text="Dauer der Zeichnung: ").grid(row=1,column=2,sticky=W,padx=4,pady=4)
Label(haupt_fenster, text="Punkte pro Sekunde: ").grid(row=2,column=2,sticky=W,padx=4,pady=4)

Label(haupt_fenster, text="Aufloesung ").grid(row=12,column=0,sticky=W,padx=4,pady=4)
Label(haupt_fenster, text="Linienfarbe").grid(row=6,column=2,sticky=W,padx=4,pady=4)
Label(haupt_fenster, text="Hintergrundfarbe").grid(row=7,column=2,sticky=W,padx=4,pady=4)
Label(haupt_fenster, text="Linienbreite").grid(row=13,column=0,sticky=W,padx=4,pady=4)
Label(haupt_fenster, text="Simulationsgeschwindigkeit:").grid(row=10,column=2,sticky=W,padx=4,pady=4)
Label(haupt_fenster, text="Simulationszoom:").grid(row=11,column=2,sticky=W,padx=4,pady=4)

#EIngabefelder einrichten
eingabe_a = Entry(haupt_fenster)
eingabe_b = Entry(haupt_fenster)
eingabe_o = Entry(haupt_fenster)
eingabe_d = Entry(haupt_fenster)
eingabe_e = Entry(haupt_fenster)
eingabe_r1 = Entry(haupt_fenster)
eingabe_r2 = Entry(haupt_fenster)
eingabe_N = Entry(haupt_fenster)

eingabe_duration = Entry(haupt_fenster)
eingabe_dots_per_second = Entry(haupt_fenster)
eingabe_geschw_plattform1 = Entry(haupt_fenster)
eingabe_geschw_plattform2 = Entry(haupt_fenster)
eingabe_geschw_teller = Entry(haupt_fenster)
eingabe_Simulationsgeschwindigkeit = Entry(haupt_fenster)
eingabe_Simulaitonszoom = Entry(haupt_fenster)

eingabe_verlaengern = ttk.Combobox(haupt_fenster, values=["d","e"])

eingabe_resolution = ttk.Combobox(haupt_fenster, values=["800  *  800", "1600 * 1600", "2400 * 2400", "3000 * 3000", "4000 * 4000", "6000 * 6000", "8000 * 8000", "9000 * 9000"])
eingabe_width_of_line = Entry(haupt_fenster)

#Eingabefelder auf einen korrekten Beispielwert stellen, damit der Benutzer eine Idee erhaelt, welche Werte verlangt werden.
eingabe_a.insert(END,'4')
eingabe_b.insert(END,'3')
eingabe_o.insert(END,'6')
eingabe_d.insert(END,'35')
eingabe_e.insert(END,'40')
eingabe_r1.insert(END,'45')
eingabe_r2.insert(END,'50')
eingabe_N.insert(END,'60')

eingabe_duration.insert(END,'1800')
eingabe_dots_per_second.insert(END,'10')
eingabe_geschw_plattform1.insert(END,'80')
eingabe_geschw_plattform2.insert(END,'81')
eingabe_geschw_teller.insert(END,'0.2')
eingabe_Simulationsgeschwindigkeit.insert(END,'1')
eingabe_Simulaitonszoom.insert(END,'1')

eingabe_verlaengern.current(0)
eingabe_resolution.current(3)
eingabe_width_of_line.insert(END,'1')

#Eingabefelder ins Gitter einfuegen
eingabe_a.grid(row=1, column=1,padx=4,pady=4)
eingabe_b.grid(row=2, column=1,padx=4,pady=4)
eingabe_o.grid(row=4, column=1,padx=4,pady=4)
eingabe_d.grid(row=5, column=1,padx=4,pady=4)
eingabe_e.grid(row=6, column=1,padx=4,pady=4)
eingabe_r1.grid(row=7, column=1,padx=4,pady=4)
eingabe_r2.grid(row=8, column=1,padx=4,pady=4)
eingabe_N.grid(row=9, column=1,padx=4,pady=4)

eingabe_duration.grid(row=1, column=3,padx=4,pady=4)
eingabe_dots_per_second.grid(row=2, column=3,padx=4,pady=4)
eingabe_geschw_plattform1.grid(row=3, column=3,padx=4,pady=4)
eingabe_geschw_plattform2.grid(row=4, column=3,padx=4,pady=4)
eingabe_geschw_teller.grid(row=5, column=3,padx=4,pady=4)

eingabe_verlaengern.grid(row=3,column=1)
eingabe_resolution.grid(column=1, row=12)
eingabe_width_of_line.grid(row=13,column=1,padx=4,pady=4)
eingabe_Simulationsgeschwindigkeit.grid(row=10,column=3,padx=4,pady=4)
eingabe_Simulaitonszoom.grid(row=11,column=3,padx=4,pady=4)

"""#Bild einsetzen
photo_file = "."+chr(92)+"Hintergrundbild.gif"
image = PhotoImage(file=photo_file)
label = Label(image=image)
label.grid(row=0,column=5,rowspan=14)"""

#Knoepfe einrichten
simulate_spirograph_button_ = Button(master=haupt_fenster, text="Simulieren", command=simulate_spirograph_button).grid(row=9,column=3,sticky=W,padx=4,pady=4)
draw_picture_button_ = Button(master=haupt_fenster, text="Bild zeichnen",command=show_punkteliste_button).grid(row=9,column=2,sticky=W,padx=4,pady=4)
save_to_png_button_ = Button(master=haupt_fenster, text="Speichern",command=save_punkteliste_to_png_).grid(row=12,column=2,sticky=W,padx=4,pady=4)
check_values_button_ = Button(master=haupt_fenster, text='Werte Pruefen' ,command=check_values_button).grid(row=8, column=3, sticky=W,padx=4,pady=4)
change_background_color_button_ = Button(master=haupt_fenster,text="Farbe aendern",command=choose_background_color_button).grid(row=7,column=3,sticky=W,padx=4,pady=4)
change_line_color_button_ = Button(master=haupt_fenster,text="Farbe aendern",command=choose_line_color_button).grid(row=6,column=3,sticky=W,padx=4,pady=4)
Export_to_Spirograph_button_ = Button(master=haupt_fenster,text="Exportieren -->",command=export_to_spirograph).grid(row=12,column=3,sticky=W,padx=4,pady=4)
settings_button_ = Button(master=haupt_fenster,text="Einstellungen",command=settings).grid(row=13,column=3,sticky=W,padx=4,pady=4)
find_values_button = Button(master=haupt_fenster,text="Werte generieren",command=find_values).grid(row=8,column=2,sticky=W,padx=4,pady=4)

haupt_fenster.mainloop()