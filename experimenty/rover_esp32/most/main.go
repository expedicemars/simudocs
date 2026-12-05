// Most mezi MQTT serverem EMMC a veřejným MQTT serverem pro simulaci roveru ve Wokwi.
//
// Simulované ESP32-S3 ve Wokwi (na wokwi.com) vidí jen internet, ne místní síť s MQTT serverem
// 10.20.0.11. Most běží na počítači v místní síti a přeposílá:
//
//	místní  rover/cmd                    ->  veřejný  emmc-sim/rover/cmd
//	veřejný emmc-sim/rover/online, state ->  místní   rover/online, rover/state   (retained)
//
// Ovladače (OvladacRoveru.exe, skafandry) tak zůstanou připojené na místní server a simulace
// se pro ně chová jako skutečný rover. Když most skončí, pošle na místní server rover/online = offline.
package main

import (
	"flag"
	"fmt"
	"log"
	"math/rand"
	"os"
	"os/signal"
	"strings"
	"time"

	mqtt "github.com/eclipse/paho.mqtt.golang"
)

func client(name, addr, user, pass string, will func(o *mqtt.ClientOptions), onConn func(c mqtt.Client)) mqtt.Client {
	if !strings.Contains(addr, "://") {
		addr = "tcp://" + addr
	}
	o := mqtt.NewClientOptions().AddBroker(addr).
		SetClientID(fmt.Sprintf("rover-most-%s-%05d", name, rand.Intn(100000))).
		SetUsername(user).SetPassword(pass).
		SetKeepAlive(10 * time.Second).SetConnectTimeout(5 * time.Second).
		SetAutoReconnect(true).SetConnectRetry(true).SetConnectRetryInterval(3 * time.Second).
		SetMaxReconnectInterval(5 * time.Second).SetCleanSession(true)
	if will != nil {
		will(o)
	}
	o.SetOnConnectHandler(func(c mqtt.Client) {
		log.Printf("[%s] připojeno k %s", name, addr)
		onConn(c)
	})
	o.SetConnectionLostHandler(func(_ mqtt.Client, err error) { log.Printf("[%s] spojení ztraceno: %v", name, err) })
	c := mqtt.NewClient(o)
	log.Printf("[%s] připojuji k %s…", name, addr)
	c.Connect()
	return c
}

func main() {
	local := flag.String("local", "10.20.0.11:1883", "místní MQTT server (EMMC)")
	user := flag.String("user", "rover", "jméno pro místní server (prázdné = bez přihlášení)")
	pass := flag.String("pass", "Mars-2026", "heslo pro místní server")
	prefix := flag.String("prefix", "rover", "kořen témat na místním serveru")
	public := flag.String("public", "broker.hivemq.com:1883", "veřejný MQTT server, ke kterému se připojuje simulace")
	simPrefix := flag.String("sim-prefix", "emmc-sim/rover", "kořen témat simulace na veřejném serveru (stejný jako PREFIX v programu)")
	flag.Parse()
	log.SetFlags(log.Ltime)

	var loc, pub mqtt.Client

	// veřejný -> místní: stav simulovaného roveru
	pub = client("veřejný", *public, "", "", nil, func(c mqtt.Client) {
		for _, t := range []string{"online", "state"} {
			t := t
			c.Subscribe(*simPrefix+"/"+t, 1, func(_ mqtt.Client, m mqtt.Message) {
				log.Printf("rover -> %s/%s = %q", *prefix, t, m.Payload())
				if loc != nil && loc.IsConnected() {
					loc.Publish(*prefix+"/"+t, 1, true, m.Payload())
				}
			})
		}
	})

	// místní -> veřejný: příkazy pro rover
	loc = client("místní", *local, *user, *pass, func(o *mqtt.ClientOptions) {
		o.SetWill(*prefix+"/online", "offline", 1, true)
	}, func(c mqtt.Client) {
		c.Subscribe(*prefix+"/cmd", 0, func(_ mqtt.Client, m mqtt.Message) {
			if m.Retained() {
				return // starý příkaz uložený na serveru neposílat
			}
			log.Printf("příkaz %q -> simulace", m.Payload())
			if pub.IsConnected() {
				pub.Publish(*simPrefix+"/cmd", 0, false, m.Payload())
			}
		})
	})

	fmt.Println("==============================================")
	fmt.Printf(" Most pro simulaci roveru\n  místní:  %s  (%s/…)\n  veřejný: %s  (%s/…)\n", *local, *prefix, *public, *simPrefix)
	fmt.Println(" Ukončení: Ctrl+C nebo zavřením okna.")
	fmt.Println("==============================================")

	sig := make(chan os.Signal, 1)
	signal.Notify(sig, os.Interrupt)
	<-sig
	if loc.IsConnected() {
		loc.Publish(*prefix+"/online", 1, true, "offline").WaitTimeout(2 * time.Second)
	}
	loc.Disconnect(200)
	pub.Disconnect(200)
}
