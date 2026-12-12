// Ovladač roveru – testovací program pro základnu.
//
// Připojí se k MQTT serveru, spustí lokální rozhraní (http://127.0.0.1:<port>)
// a otevře ho v prohlížeči. Nastavení je v souboru ovladac.json vedle programu
// (při prvním spuštění se vytvoří s výchozími hodnotami).
//
// MQTT témata (popis pro rover je i v návodu Rover, kapitola Ovládání):
//
//	rover/cmd                  příkaz pro rover: FORWARD, BACKWARD, LEFT, RIGHT, STOP (QoS 0)
//	rover/online               rover: "online" / "offline" (retained, offline = poslední vůle)
//	rover/state                rover: co právě dělá, stejná slova jako příkazy (retained)
//	rover/control/active       id ovladače, který právě řídí (retained) – jen mezi ovladači
//	rover/control/<id>/online  ovladač: "online" / "offline" (retained, poslední vůle)
//
// Aktivní ovladač posílá držený příkaz opakovaně (výchozí každých 200 ms) a po puštění
// tlačítka pošle STOP. Rover má zastavit, když mu 1 s nepřijde žádný příkaz.
package main

import (
	"embed"
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"io/fs"
	"log"
	"math/rand"
	"net"
	"net/http"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"strings"
	"sync"
	"time"

	mqtt "github.com/eclipse/paho.mqtt.golang"
)

//go:embed web
var webFS embed.FS

type Config struct {
	Broker      string `json:"broker"`       // adresa MQTT serveru
	Port        int    `json:"port"`         // port MQTT serveru
	User        string `json:"user"`         // jméno
	Password    string `json:"password"`     // heslo
	ID          string `json:"id"`           // id tohoto ovladače (zakladna, skafandr1, skafandr2)
	Name        string `json:"name"`         // jméno zobrazené v rozhraní
	Prefix      string `json:"prefix"`       // kořen témat, výchozí "rover"
	RepeatMs    int    `json:"repeat_ms"`    // jak často se opakuje držený příkaz
	HTTPPort    int    `json:"http_port"`    // port lokálního rozhraní
	OpenBrowser bool   `json:"open_browser"` // otevřít prohlížeč po spuštění
}

func defaultConfig() Config {
	return Config{
		Broker: "10.20.0.11", Port: 1883, User: "rover", Password: "Mars-2026",
		ID: "zakladna", Name: "Základna (testovací ovladač)", Prefix: "rover",
		RepeatMs: 200, HTTPPort: 8765, OpenBrowser: true,
	}
}

var validCmds = map[string]bool{"FORWARD": true, "BACKWARD": true, "LEFT": true, "RIGHT": true, "STOP": true}

// ---------------------------------------------------------------- stav

type State struct {
	Connected   bool              `json:"connected"`
	ConnError   string            `json:"conn_error"`
	Broker      string            `json:"broker"`
	MyID        string            `json:"my_id"`
	MyName      string            `json:"my_name"`
	Active      string            `json:"active"`       // id aktivního ovladače
	RoverOnline string            `json:"rover_online"` // online / offline / "" (neznámé)
	RoverState  string            `json:"rover_state"`
	RoverSeen   string            `json:"rover_seen"` // čas posledního stavu
	Controllers map[string]string `json:"controllers"`
	Sending     string            `json:"sending"` // příkaz, který právě posíláme
	Log         []string          `json:"log"`
}

type App struct {
	cfg    Config
	client mqtt.Client
	mu     sync.Mutex
	st     State
	subs   map[chan []byte]bool
	held   string // držený příkaz ("" = nic)
	heldAt time.Time
}

func (a *App) t(s string) string { return a.cfg.Prefix + "/" + s }

// logf zapíše řádek do protokolu (volat se zamčeným mu).
func (a *App) logf(format string, args ...any) {
	line := time.Now().Format("15:04:05") + "  " + fmt.Sprintf(format, args...)
	log.Println(line)
	a.st.Log = append(a.st.Log, line)
	if len(a.st.Log) > 60 {
		a.st.Log = a.st.Log[len(a.st.Log)-60:]
	}
}

// broadcast pošle stav všem otevřeným oknům prohlížeče (volat se zamčeným mu).
func (a *App) broadcast() {
	b, _ := json.Marshal(a.st)
	for ch := range a.subs {
		select {
		case ch <- b:
		default:
		}
	}
}

func (a *App) isActive() bool { return a.st.Connected && a.st.Active == a.cfg.ID }

// ---------------------------------------------------------------- MQTT

func (a *App) connect() {
	o := mqtt.NewClientOptions()
	o.AddBroker(fmt.Sprintf("tcp://%s:%d", a.cfg.Broker, a.cfg.Port))
	o.SetClientID(fmt.Sprintf("ovladac-%s-%04d", a.cfg.ID, rand.Intn(10000)))
	o.SetUsername(a.cfg.User)
	o.SetPassword(a.cfg.Password)
	o.SetCleanSession(true)
	o.SetKeepAlive(5 * time.Second)
	o.SetPingTimeout(3 * time.Second)
	o.SetConnectTimeout(5 * time.Second)
	o.SetAutoReconnect(true)
	o.SetConnectRetry(true)
	o.SetConnectRetryInterval(3 * time.Second)
	o.SetMaxReconnectInterval(5 * time.Second)
	o.SetWill(a.t("control/"+a.cfg.ID+"/online"), "offline", 1, true)

	o.SetOnConnectHandler(func(c mqtt.Client) {
		a.mu.Lock()
		a.st.Connected, a.st.ConnError = true, ""
		a.logf("Připojeno k MQTT serveru %s:%d", a.cfg.Broker, a.cfg.Port)
		a.broadcast()
		a.mu.Unlock()
		c.Publish(a.t("control/"+a.cfg.ID+"/online"), 1, true, "online")
		c.SubscribeMultiple(map[string]byte{
			a.t("online"): 1, a.t("state"): 1, a.t("control/active"): 1, a.t("control/+/online"): 1,
		}, a.onMsg)
	})
	o.SetConnectionLostHandler(func(c mqtt.Client, err error) {
		a.mu.Lock()
		a.st.Connected, a.st.ConnError = false, err.Error()
		a.held, a.st.Sending = "", ""
		a.logf("Spojení se serverem ztraceno: %v", err)
		a.broadcast()
		a.mu.Unlock()
	})
	o.SetReconnectingHandler(func(c mqtt.Client, o *mqtt.ClientOptions) {
		a.mu.Lock()
		a.st.Connected = false
		a.broadcast()
		a.mu.Unlock()
	})

	a.client = mqtt.NewClient(o)
	a.mu.Lock()
	a.logf("Připojuji se k %s:%d jako „%s“…", a.cfg.Broker, a.cfg.Port, a.cfg.User)
	a.mu.Unlock()
	tok := a.client.Connect()
	go func() {
		tok.Wait()
		if err := tok.Error(); err != nil {
			a.mu.Lock()
			a.st.ConnError = err.Error()
			a.logf("Chyba připojení: %v", err)
			a.broadcast()
			a.mu.Unlock()
		}
	}()
}

func (a *App) onMsg(_ mqtt.Client, m mqtt.Message) {
	topic, payload := m.Topic(), strings.TrimSpace(string(m.Payload()))
	a.mu.Lock()
	defer a.mu.Unlock()
	switch {
	case topic == a.t("online"):
		if payload != a.st.RoverOnline {
			a.logf("Rover: %s", payload)
		}
		a.st.RoverOnline = payload
	case topic == a.t("state"):
		a.st.RoverState = payload
		a.st.RoverSeen = time.Now().Format("15:04:05")
	case topic == a.t("control/active"):
		if payload != a.st.Active {
			switch {
			case payload == a.cfg.ID:
				a.logf("Velení převzato – řídíte rover.")
			case payload != "":
				a.logf("Velení převzal ovladač „%s“ – tento ovladač je v pohotovosti.", payload)
			default:
				a.logf("Nikdo neřídí.")
			}
			if payload != a.cfg.ID {
				a.held, a.st.Sending = "", ""
			}
		}
		a.st.Active = payload
	case strings.HasPrefix(topic, a.t("control/")) && strings.HasSuffix(topic, "/online"):
		id := strings.TrimSuffix(strings.TrimPrefix(topic, a.t("control/")), "/online")
		if payload == "" {
			delete(a.st.Controllers, id)
		} else {
			a.st.Controllers[id] = payload
		}
	}
	a.broadcast()
}

func (a *App) publishCmd(cmd string) {
	if a.client != nil && a.client.IsConnected() {
		a.client.Publish(a.t("cmd"), 0, false, cmd)
	}
}

// repeater opakuje držený příkaz, aby rover věděl, že ovladač pořád žije.
func (a *App) repeater() {
	tick := time.NewTicker(time.Duration(a.cfg.RepeatMs) * time.Millisecond)
	for range tick.C {
		a.mu.Lock()
		cmd := a.held
		ok := a.isActive()
		// pojistka: když prohlížeč přestane hlásit držení tlačítka (zavřené okno), zastavit
		if cmd != "" && time.Since(a.heldAt) > 1500*time.Millisecond {
			a.logf("Okno ovladače přestalo odpovídat – STOP.")
			a.held, a.st.Sending, cmd = "", "", "STOP"
			a.broadcast()
		}
		a.mu.Unlock()
		if cmd != "" && ok {
			a.publishCmd(cmd)
		}
	}
}

// ---------------------------------------------------------------- HTTP

// /api/cmd?c=FORWARD – prohlížeč volá při stisku a pak každých 500 ms, dokud je tlačítko držené.
func (a *App) handleCmd(w http.ResponseWriter, r *http.Request) {
	cmd := strings.ToUpper(r.URL.Query().Get("c"))
	if !validCmds[cmd] {
		http.Error(w, "neznámý příkaz", 400)
		return
	}
	a.mu.Lock()
	if !a.isActive() {
		a.mu.Unlock()
		http.Error(w, "tento ovladač neřídí", 409)
		return
	}
	prev := a.held
	if cmd == "STOP" {
		a.held, a.st.Sending = "", ""
	} else {
		a.held, a.heldAt, a.st.Sending = cmd, time.Now(), cmd
	}
	if prev != a.held {
		a.logf("Příkaz %s", cmd)
		a.broadcast()
	}
	a.mu.Unlock()
	if prev != cmd {
		a.publishCmd(cmd)
	}
	if cmd == "STOP" && prev != "" {
		go func() { // STOP pro jistotu ještě dvakrát
			for i := 0; i < 2; i++ {
				time.Sleep(60 * time.Millisecond)
				a.publishCmd("STOP")
			}
		}()
	}
	w.WriteHeader(204)
}

func (a *App) handleTake(w http.ResponseWriter, r *http.Request) {
	a.mu.Lock()
	ok := a.st.Connected
	a.mu.Unlock()
	if !ok {
		http.Error(w, "nepřipojeno k MQTT serveru", 409)
		return
	}
	a.publishCmd("STOP") // nový řidič začíná ze stání
	a.client.Publish(a.t("control/active"), 1, true, a.cfg.ID).WaitTimeout(3 * time.Second)
	w.WriteHeader(204)
}

func (a *App) handleRelease(w http.ResponseWriter, r *http.Request) {
	a.mu.Lock()
	act := a.isActive()
	a.held, a.st.Sending = "", ""
	a.mu.Unlock()
	if act {
		a.publishCmd("STOP")
		a.client.Publish(a.t("control/active"), 1, true, "").WaitTimeout(3 * time.Second)
	}
	w.WriteHeader(204)
}

func (a *App) handleEvents(w http.ResponseWriter, r *http.Request) {
	fl, ok := w.(http.Flusher)
	if !ok {
		http.Error(w, "stream nepodporován", 500)
		return
	}
	w.Header().Set("Content-Type", "text/event-stream")
	w.Header().Set("Cache-Control", "no-cache")
	ch := make(chan []byte, 8)
	a.mu.Lock()
	a.subs[ch] = true
	b, _ := json.Marshal(a.st)
	a.mu.Unlock()
	defer func() {
		a.mu.Lock()
		delete(a.subs, ch)
		a.mu.Unlock()
	}()
	fmt.Fprintf(w, "data: %s\n\n", b)
	fl.Flush()
	ping := time.NewTicker(10 * time.Second)
	defer ping.Stop()
	for {
		select {
		case <-r.Context().Done():
			return
		case b := <-ch:
			fmt.Fprintf(w, "data: %s\n\n", b)
			fl.Flush()
		case <-ping.C:
			fmt.Fprint(w, ": ping\n\n")
			fl.Flush()
		}
	}
}

// ---------------------------------------------------------------- start

func loadConfig(path string) (Config, error) {
	cfg := defaultConfig()
	b, err := os.ReadFile(path)
	if errors.Is(err, os.ErrNotExist) {
		out, _ := json.MarshalIndent(cfg, "", "  ")
		if werr := os.WriteFile(path, out, 0o644); werr == nil {
			log.Printf("Vytvořen soubor s nastavením %s – upravte v něm adresu serveru, jméno a heslo.", path)
		}
		return cfg, nil
	}
	if err != nil {
		return cfg, err
	}
	if err := json.Unmarshal(b, &cfg); err != nil {
		return cfg, fmt.Errorf("chyba v %s: %w", path, err)
	}
	// starší verze zapisovala do ovladac.json vymyšlenou adresu; nahradit skutečným serverem EMMC
	if cfg.Broker == "" || cfg.Broker == "192.168.50.10" {
		cfg.Broker = defaultConfig().Broker
		var raw map[string]any
		if json.Unmarshal(b, &raw) == nil {
			raw["broker"] = cfg.Broker
			if out, err := json.MarshalIndent(raw, "", "  "); err == nil && os.WriteFile(path, out, 0o644) == nil {
				log.Printf("V %s opravena adresa serveru na %s.", path, cfg.Broker)
			}
		}
	}
	if cfg.Prefix == "" {
		cfg.Prefix = "rover"
	}
	if cfg.RepeatMs < 50 {
		cfg.RepeatMs = 200
	}
	if cfg.ID == "" {
		cfg.ID = "zakladna"
	}
	return cfg, nil
}

func openBrowser(url string) {
	var c *exec.Cmd
	switch runtime.GOOS {
	case "windows":
		c = exec.Command("rundll32", "url.dll,FileProtocolHandler", url)
	case "darwin":
		c = exec.Command("open", url)
	default:
		c = exec.Command("xdg-open", url)
	}
	_ = c.Start()
}

func exeDir() string {
	p, err := os.Executable()
	if err != nil {
		return "."
	}
	return filepath.Dir(p)
}

func fail(err error) {
	log.Println(err)
	fmt.Println("Stiskněte Enter pro ukončení.")
	fmt.Scanln()
	os.Exit(1)
}

func main() {
	cfgPath := flag.String("config", filepath.Join(exeDir(), "ovladac.json"), "soubor s nastavením")
	noBrowser := flag.Bool("no-browser", false, "neotevírat prohlížeč")
	flag.Parse()
	log.SetFlags(0)

	cfg, err := loadConfig(*cfgPath)
	if err != nil {
		fail(err)
	}
	a := &App{cfg: cfg, subs: map[chan []byte]bool{}}
	a.st = State{Broker: fmt.Sprintf("%s:%d", cfg.Broker, cfg.Port), MyID: cfg.ID, MyName: cfg.Name,
		Controllers: map[string]string{}, Log: []string{}}

	sub, _ := fs.Sub(webFS, "web")
	mux := http.NewServeMux()
	mux.Handle("/", http.FileServer(http.FS(sub)))
	mux.HandleFunc("/api/cmd", a.handleCmd)
	mux.HandleFunc("/api/take", a.handleTake)
	mux.HandleFunc("/api/release", a.handleRelease)
	mux.HandleFunc("/api/events", a.handleEvents)

	ln, err := net.Listen("tcp", fmt.Sprintf("127.0.0.1:%d", cfg.HTTPPort))
	if err != nil {
		if ln, err = net.Listen("tcp", "127.0.0.1:0"); err != nil { // port obsazený – vezmi volný
			fail(err)
		}
	}
	url := "http://" + ln.Addr().String() + "/"

	a.connect()
	go a.repeater()

	fmt.Println("==============================================")
	fmt.Println(" Ovladač roveru –", cfg.Name)
	fmt.Println(" Rozhraní:", url)
	fmt.Println(" Toto okno nechte otevřené, zavřením ovladač ukončíte.")
	fmt.Println("==============================================")
	if cfg.OpenBrowser && !*noBrowser {
		openBrowser(url)
	}
	fail(http.Serve(ln, mux))
}
