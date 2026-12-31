package br.bluevox.controle;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.net.DatagramPacket;
import java.net.DatagramSocket;
import java.net.HttpURLConnection;
import java.net.InetAddress;
import java.net.URL;
import java.util.HashSet;
import java.util.Set;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Procura o controle.py do BlueVox na rede local. Só usa java.net, para poder testar fora do Android.
 * 1) Pergunta "BLUEVOX?" por broadcast UDP na porta 50808 (o controle.py responde quem é).
 * 2) Ao mesmo tempo, pergunta /ping na porta 8080 a cada endereço da rede (para redes que bloqueiam broadcast).
 */
public class Descoberta {
    public static final int PORTA_BUSCA = 50808;
    public static final int PORTA_HTTP = 8080;

    public static class Servidor {
        public final String nome;
        public final String ip;
        public final int porta;
        public Servidor(String nome, String ip, int porta) { this.nome = nome; this.ip = ip; this.porta = porta; }
        public String url() { return "http://" + ip + ":" + porta + "/"; }
    }

    public interface Ouvinte { void achou(Servidor s); }

    private static final Pattern NOME = Pattern.compile("\"nome\"\\s*:\\s*\"((?:[^\"\\\\]|\\\\.)*)\"");
    private static final Pattern PORTA = Pattern.compile("\"porta\"\\s*:\\s*(\\d{1,5})");

    /** Lê a resposta do controle.py. Devolve null se não for o BlueVox. */
    public static Servidor ler(String json, String ip, int portaPadrao) {
        if (json == null || json.indexOf("\"bluevox-controle\"") < 0) return null;
        Matcher n = NOME.matcher(json);
        String nome = n.find() ? n.group(1).replace("\\\"", "\"").replace("\\\\", "\\") : ip;
        if (nome.length() > 40) nome = nome.substring(0, 40);
        int porta = portaPadrao;
        Matcher p = PORTA.matcher(json);
        if (p.find()) {
            int v = Integer.parseInt(p.group(1));
            if (v > 0 && v < 65536) porta = v;
        }
        return new Servidor(nome, ip, porta);
    }

    /**
     * Procura por até tempoMs e chama o ouvinte uma vez para cada PC achado. Bloqueia: chame fora da tela.
     * ipLocal: o IP do celular na Wi-Fi (para varrer a rede); broadcast: o endereço de broadcast, ou null.
     */
    public static void procurar(final String ipLocal, final String broadcast, final int tempoMs, final Ouvinte ouvinte) {
        final Set<String> achados = new HashSet<String>();
        final long fim = System.currentTimeMillis() + tempoMs;
        final Object trava = new Object();

        Thread udp = new Thread(new Runnable() {
            public void run() {
                DatagramSocket sock = null;
                try {
                    sock = new DatagramSocket();
                    sock.setBroadcast(true);
                    sock.setSoTimeout(250);
                    byte[] pergunta = "BLUEVOX?".getBytes("UTF-8");
                    byte[] buf = new byte[600];
                    long proximoEnvio = 0;
                    while (System.currentTimeMillis() < fim) {
                        if (System.currentTimeMillis() >= proximoEnvio) {
                            enviar(sock, pergunta, "255.255.255.255");
                            if (broadcast != null) enviar(sock, pergunta, broadcast);
                            proximoEnvio = System.currentTimeMillis() + 700;
                        }
                        DatagramPacket resp = new DatagramPacket(buf, buf.length);
                        try {
                            sock.receive(resp);
                        } catch (java.net.SocketTimeoutException e) {
                            continue;
                        }
                        String ip = resp.getAddress().getHostAddress();
                        Servidor s = ler(new String(resp.getData(), 0, resp.getLength(), "UTF-8"), ip, PORTA_HTTP);
                        if (s != null) avisar(s, achados, trava, ouvinte);
                    }
                } catch (Exception e) {
                    // sem broadcast nesta rede: a varredura abaixo cobre
                } finally {
                    if (sock != null) sock.close();
                }
            }
        });
        udp.start();

        String prefixo = prefixoDaRede(ipLocal);
        if (prefixo != null) {
            ExecutorService grupo = Executors.newFixedThreadPool(64);
            for (int i = 1; i <= 254; i++) {
                final String ip = prefixo + i;
                if (ip.equals(ipLocal)) continue;
                grupo.execute(new Runnable() {
                    public void run() {
                        if (System.currentTimeMillis() > fim) return;
                        Servidor s = perguntarHttp(ip, PORTA_HTTP);
                        if (s != null) avisar(s, achados, trava, ouvinte);
                    }
                });
            }
            grupo.shutdown();
            try { grupo.awaitTermination(Math.max(1, fim - System.currentTimeMillis()) + 1500, TimeUnit.MILLISECONDS); } catch (InterruptedException e) { }
            grupo.shutdownNow();
        }
        try { udp.join(Math.max(1, fim - System.currentTimeMillis()) + 500); } catch (InterruptedException e) { }
    }

    private static void enviar(DatagramSocket sock, byte[] dados, String destino) {
        try {
            sock.send(new DatagramPacket(dados, dados.length, InetAddress.getByName(destino), PORTA_BUSCA));
        } catch (Exception e) { }
    }

    private static void avisar(Servidor s, Set<String> achados, Object trava, Ouvinte ouvinte) {
        synchronized (trava) {
            if (!achados.add(s.ip + ":" + s.porta)) return;
            ouvinte.achou(s);
        }
    }

    /** "192.168.0.15" vira "192.168.0." (só redes locais, para não sair varrendo a internet). */
    public static String prefixoDaRede(String ip) {
        if (ip == null) return null;
        String[] p = ip.split("\\.");
        if (p.length != 4) return null;
        try {
            int a = Integer.parseInt(p[0]), b = Integer.parseInt(p[1]);
            boolean local = a == 10 || (a == 172 && b >= 16 && b <= 31) || (a == 192 && b == 168);
            if (!local) return null;
        } catch (NumberFormatException e) {
            return null;
        }
        return p[0] + "." + p[1] + "." + p[2] + ".";
    }

    /** Pergunta /ping a um endereço. Devolve o PC se for o controle do BlueVox. */
    public static Servidor perguntarHttp(String ip, int porta) {
        HttpURLConnection c = null;
        try {
            c = (HttpURLConnection) new URL("http://" + ip + ":" + porta + "/ping").openConnection();
            c.setConnectTimeout(700);
            c.setReadTimeout(900);
            c.setUseCaches(false);
            if (c.getResponseCode() != 200) return null;
            InputStream in = c.getInputStream();
            ByteArrayOutputStream out = new ByteArrayOutputStream();
            byte[] buf = new byte[512];
            int n;
            while ((n = in.read(buf)) > 0 && out.size() < 2000) out.write(buf, 0, n);
            return ler(out.toString("UTF-8"), ip, porta);
        } catch (Exception e) {
            return null;
        } finally {
            if (c != null) c.disconnect();
        }
    }
}
