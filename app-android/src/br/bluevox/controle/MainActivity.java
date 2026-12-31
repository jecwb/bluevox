package br.bluevox.controle;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Context;
import android.content.DialogInterface;
import android.content.SharedPreferences;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.net.DhcpInfo;
import android.net.wifi.WifiManager;
import android.os.Build;
import android.os.Bundle;
import android.text.InputType;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowManager;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ProgressBar;
import android.widget.ScrollView;
import android.widget.TextView;

import java.net.Inet4Address;
import java.net.InetAddress;
import java.net.NetworkInterface;
import java.util.Collections;

/**
 * App do controle remoto do BlueVox: procura o PC da TV (controle.py) na Wi-Fi,
 * mostra a lista, e com um toque abre o controle em tela cheia.
 */
public class MainActivity extends Activity {
    private static final int COR_FUNDO = Color.rgb(5, 7, 10);
    private static final int COR_TEXTO = Color.rgb(232, 236, 241);
    private static final int COR_CINZA = Color.rgb(139, 149, 167);
    private static final int COR_AZUL = Color.rgb(37, 99, 235);
    private static final int COR_ROXO = Color.rgb(124, 58, 237);

    private LinearLayout lista;
    private TextView aviso;
    private ProgressBar girando;
    private Button botaoProcurar;
    private WebView web;
    private boolean procurando = false;
    private int achados = 0;
    private int rodada = 0;

    @Override
    protected void onCreate(Bundle salvo) {
        super.onCreate(salvo);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        mostrarLista();
    }

    private int dp(int v) { return (int) (v * getResources().getDisplayMetrics().density + 0.5f); }

    private SharedPreferences prefs() { return getSharedPreferences("controle", Context.MODE_PRIVATE); }

    private GradientDrawable fundo(int cor, int raio) {
        GradientDrawable g = new GradientDrawable();
        g.setColor(cor);
        g.setCornerRadius(dp(raio));
        return g;
    }

    // ---------- tela da lista ----------
    private void mostrarLista() {
        if (web != null) { web.destroy(); web = null; }
        mostrarBarras();
        LinearLayout raiz = new LinearLayout(this);
        raiz.setOrientation(LinearLayout.VERTICAL);
        raiz.setBackgroundColor(COR_FUNDO);
        raiz.setPadding(dp(20), dp(28), dp(20), dp(20));

        TextView titulo = new TextView(this);
        titulo.setText("BLUEVOX");
        titulo.setTextColor(COR_TEXTO);
        titulo.setTextSize(28);
        titulo.setTypeface(Typeface.DEFAULT_BOLD);
        titulo.setGravity(Gravity.CENTER);
        raiz.addView(titulo);

        TextView sub = new TextView(this);
        sub.setText("Controle remoto");
        sub.setTextColor(COR_CINZA);
        sub.setTextSize(16);
        sub.setGravity(Gravity.CENTER);
        sub.setPadding(0, 0, 0, dp(18));
        raiz.addView(sub);

        LinearLayout linhaAviso = new LinearLayout(this);
        linhaAviso.setOrientation(LinearLayout.HORIZONTAL);
        linhaAviso.setGravity(Gravity.CENTER_VERTICAL);
        girando = new ProgressBar(this);
        linhaAviso.addView(girando, new LinearLayout.LayoutParams(dp(28), dp(28)));
        aviso = new TextView(this);
        aviso.setTextColor(COR_TEXTO);
        aviso.setTextSize(16);
        aviso.setPadding(dp(10), 0, 0, 0);
        linhaAviso.addView(aviso, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1));
        raiz.addView(linhaAviso);

        ScrollView rolagem = new ScrollView(this);
        lista = new LinearLayout(this);
        lista.setOrientation(LinearLayout.VERTICAL);
        lista.setPadding(0, dp(14), 0, dp(14));
        rolagem.addView(lista);
        raiz.addView(rolagem, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 0, 1));

        botaoProcurar = botao("Procurar de novo", COR_AZUL);
        botaoProcurar.setOnClickListener(new View.OnClickListener() {
            public void onClick(View v) { procurar(); }
        });
        raiz.addView(botaoProcurar, margem());

        Button digitar = botao("Digitar o endereço", Color.rgb(31, 41, 55));
        digitar.setOnClickListener(new View.OnClickListener() {
            public void onClick(View v) { pedirEndereco(); }
        });
        raiz.addView(digitar, margem());

        setContentView(raiz);
        procurar();
    }

    private Button botao(String texto, int cor) {
        Button b = new Button(this);
        b.setText(texto);
        b.setAllCaps(false);
        b.setTextColor(Color.WHITE);
        b.setTextSize(18);
        b.setBackgroundDrawable(fundo(cor, 14));
        b.setMinHeight(dp(56));
        return b;
    }

    private LinearLayout.LayoutParams margem() {
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        lp.topMargin = dp(10);
        return lp;
    }

    private void procurar() {
        if (procurando) return;
        procurando = true;
        achados = 0;
        final int minhaRodada = ++rodada;
        lista.removeAllViews();
        girando.setVisibility(View.VISIBLE);
        botaoProcurar.setEnabled(false);
        aviso.setText("Procurando o PC da TV na rede…");
        final String[] rede = redeDoCelular();
        if (rede[0] == null) {
            procurando = false;
            girando.setVisibility(View.GONE);
            botaoProcurar.setEnabled(true);
            aviso.setText("Ligue a Wi-Fi do celular, na mesma rede do PC da TV, e toque em Procurar de novo.");
            return;
        }
        new Thread(new Runnable() {
            public void run() {
                Descoberta.procurar(rede[0], rede[1], 4000, new Descoberta.Ouvinte() {
                    public void achou(final Descoberta.Servidor s) {
                        runOnUiThread(new Runnable() {
                            public void run() { if (minhaRodada == rodada) mostrarServidor(s); }
                        });
                    }
                });
                runOnUiThread(new Runnable() {
                    public void run() {
                        if (minhaRodada != rodada) return;
                        procurando = false;
                        girando.setVisibility(View.GONE);
                        botaoProcurar.setEnabled(true);
                        if (achados == 0) aviso.setText("Não achei o controle na rede. Confira se o controle está ligado no PC da TV (pelo atalho) e se o celular está na mesma Wi-Fi.");
                        else aviso.setText(achados == 1 ? "Achei 1 PC. Toque nele para abrir o controle." : "Achei " + achados + " PCs. Toque no da TV.");
                    }
                });
            }
        }).start();
    }

    private void mostrarServidor(final Descoberta.Servidor s) {
        achados++;
        aviso.setText("Achei! Toque para abrir o controle.");
        boolean ultimo = (s.ip + ":" + s.porta).equals(prefs().getString("ultimo", ""));
        Button b = botao(s.nome + "\n" + s.ip + (ultimo ? "   (último usado)" : ""), COR_ROXO);
        b.setMinHeight(dp(84));
        b.setGravity(Gravity.CENTER);
        b.setOnClickListener(new View.OnClickListener() {
            public void onClick(View v) { abrir(s.ip, s.porta, s.url()); }
        });
        if (ultimo) lista.addView(b, 0, margem()); else lista.addView(b, margem());
    }

    private void pedirEndereco() {
        final EditText campo = new EditText(this);
        campo.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_URI);
        campo.setHint("192.168.0.10");
        campo.setText(prefs().getString("ultimo", ""));
        new AlertDialog.Builder(this)
                .setTitle("Endereço do PC da TV")
                .setMessage("O endereço aparece no terminal quando o controle liga.")
                .setView(campo)
                .setPositiveButton("Abrir", new DialogInterface.OnClickListener() {
                    public void onClick(DialogInterface d, int w) {
                        String t = campo.getText().toString().trim().replaceFirst("^https?://", "").replaceAll("/.*$", "");
                        if (!t.matches("^[0-9]{1,3}(\\.[0-9]{1,3}){3}(:[0-9]{1,5})?$")) {
                            aviso.setText("Endereço inválido. Use só os números, como 192.168.0.10");
                            return;
                        }
                        String ip = t.contains(":") ? t.substring(0, t.indexOf(':')) : t;
                        int porta = t.contains(":") ? Integer.parseInt(t.substring(t.indexOf(':') + 1)) : Descoberta.PORTA_HTTP;
                        abrir(ip, porta, "http://" + ip + ":" + porta + "/");
                    }
                })
                .setNegativeButton("Cancelar", null)
                .show();
    }

    /** IP do celular na Wi-Fi e o broadcast da rede. */
    private String[] redeDoCelular() {
        String ip = null, bc = null;
        try {
            WifiManager wm = (WifiManager) getApplicationContext().getSystemService(Context.WIFI_SERVICE);
            DhcpInfo d = wm != null ? wm.getDhcpInfo() : null;
            if (d != null && d.ipAddress != 0) {
                ip = intParaIp(d.ipAddress);
                if (d.netmask != 0) bc = intParaIp((d.ipAddress & d.netmask) | ~d.netmask);
            }
        } catch (Exception e) { }
        if (ip == null) {
            try {
                for (NetworkInterface ni : Collections.list(NetworkInterface.getNetworkInterfaces())) {
                    if (!ni.isUp() || ni.isLoopback()) continue;
                    for (InetAddress a : Collections.list(ni.getInetAddresses())) {
                        if (a instanceof Inet4Address && a.isSiteLocalAddress()) { ip = a.getHostAddress(); break; }
                    }
                    if (ip != null) break;
                }
            } catch (Exception e) { }
        }
        return new String[] { ip, bc };
    }

    private static String intParaIp(int v) {
        return (v & 255) + "." + ((v >> 8) & 255) + "." + ((v >> 16) & 255) + "." + ((v >> 24) & 255);
    }

    // ---------- tela do controle ----------
    private void abrir(String ip, int porta, String url) {
        rodada++; // descarta o que a busca ainda achar
        procurando = false;
        prefs().edit().putString("ultimo", ip + ":" + porta).apply();
        web = new WebView(this);
        web.setBackgroundColor(COR_FUNDO);
        WebSettings ws = web.getSettings();
        ws.setJavaScriptEnabled(true);
        ws.setDomStorageEnabled(true);
        ws.setCacheMode(WebSettings.LOAD_NO_CACHE);
        web.setWebChromeClient(new WebChromeClient());
        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView v, String u) { return false; } // tudo abre aqui dentro
            @Override
            public void onReceivedError(WebView v, int codigo, String descricao, String falhou) {
                mostrarLista();
                aviso.setText("Não consegui abrir o controle. Confira se ele está ligado no PC da TV.");
            }
        });
        setContentView(web);
        esconderBarras();
        web.loadUrl(url);
    }

    private void esconderBarras() {
        if (Build.VERSION.SDK_INT >= 19) {
            getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_FULLSCREEN
                    | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
                    | View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
                    | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
        } else {
            getWindow().addFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN);
        }
    }

    private void mostrarBarras() {
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_VISIBLE);
        getWindow().clearFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN);
    }

    @Override
    public void onWindowFocusChanged(boolean foco) {
        super.onWindowFocusChanged(foco);
        if (foco && web != null) esconderBarras();
    }

    @Override
    public void onBackPressed() {
        // no controle, voltar leva para a lista de PCs; na lista, fecha o app
        if (web != null) mostrarLista();
        else super.onBackPressed();
    }

    @Override
    protected void onDestroy() {
        if (web != null) web.destroy();
        super.onDestroy();
    }
}
