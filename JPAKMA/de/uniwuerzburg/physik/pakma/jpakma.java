package de.uniwuerzburg.physik.pakma;

import javax.swing.*;
import java.awt.*;
import java.util.*;
import java.net.URL;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.util.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.widget.gauges.*;
import de.uniwuerzburg.physik.pakma.gui.widget.graphwidget.*;
import de.uniwuerzburg.physik.pakma.gui.widget.plotter3d.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;
import de.uniwuerzburg.physik.pakma.gui.action.RunScriptAction;

// ---------- Main ---------

public class jpakma {
    protected static String[] args = null;
    protected static Application app = null;

    static public void main(String args[]) {
        app = new PakmaApplication(args);
    }
}

// ------ Application ------

class PakmaApplication extends Application {
    private URL base = null;
    private About about = null;
    private MainFrame mainFrame = null;
    ZipperyDoo zip;

    public PakmaApplication(String[] args) {
        super(args);
        setup();
    }

    public PakmaApplication(String[] args, Container pane, URL base) {
        super(args, pane);
        this.base = base;
        setup();
    }

    protected void createWidgetFactory() {
        // Widgets der Animationsanzeige
        WidgetFactory.add(new OvalWidget(), 0);
        WidgetFactory.add(new RectWidget(), 0);
        WidgetFactory.add(new LabeledWidget(), 0);
        WidgetFactory.add(new ButtonWidget(), 0);
        WidgetFactory.add(new EditWidget(), 0);
        WidgetFactory.add(new ChoiceWidget(), 0);
        WidgetFactory.add(new OptionWidget(), 0);
        WidgetFactory.add(new ScrollbarWidget(), 0);
        WidgetFactory.add(new TouchpadWidget(), 0);
        WidgetFactory.add(new PolygonWidget(), 0);
        WidgetFactory.add(new SpringWidget(), 0);
        WidgetFactory.add(new ArrowWidget(), 0);
        WidgetFactory.add(new SimpleArrowWidget(), 0);
        WidgetFactory.add(new VectorWidget(), 0);
        WidgetFactory.add(new PinWidget(), 1);
        WidgetFactory.add(new GraphWidget(), 0);
        WidgetFactory.add(new SimpleWidget(), 0);
        WidgetFactory.add(new TextWidget(), 0);
        WidgetFactory.add(new BarWidget(), 0);
        WidgetFactory.add(new AnalogGaugeWidget(), 0);
        WidgetFactory.add(new LinearGaugeWidget(), 0);
        WidgetFactory.add(new DigitGaugeWidget(), 0);
        WidgetFactory.add(new ThermometerWidget(), 0);
        WidgetFactory.add(new CoordinateWidget(), 0);
        WidgetFactory.add(new MouseMeasureWidget(), 0);
        WidgetFactory.add(new Plotter3DWidget(), 0);
        WidgetFactory.add(new TextViewWidget(), 0);
        WidgetFactory.add(new TextAreaWidget(), 0);
        WidgetFactory.add(new ChainVectorWidget(), 0);
        WidgetFactory.add(new MultiVectorWidget(), 0);
        // Widgets des Physikalischen Modells
        WidgetFactory.add(new ConnectionWidget(), 1);
        WidgetFactory.add(new PMConstantWidget(), 0);
        WidgetFactory.add(new PMFunctionWidget(), 0);
        WidgetFactory.add(new PMCumulateWidget(), 0);
        WidgetFactory.add(new PMVariationWidget(), 0);
        WidgetFactory.add(new PMMeasureWidget(), 0);
        WidgetFactory.add(new PMAdoptWidget(), 0);
        WidgetFactory.add(new PMSteerWidget(), 0);
        WidgetFactory.add(new PMTextWidget(), 0);
        WidgetFactory.add(new PMTriggerWidget(), 0);
        // Sonder-Widgets
        WidgetFactory.add(new PreviewPMWidget(), 1);
        WidgetFactory.add(new PreviewPresentationWidget(), 1);
        // just for testing
        WidgetFactory.add(new MultiImageWidget(), 0);
    }

    protected void setup() {
        /*
         * Debug-Code fuer ZipperyDoo
         * try {
         * zip = new ZipperyDoo( (new java.io.File( "/me.zip" )).toURL() );
         * java.io.File[] f = zip.listFiles();
         * for ( int i=0; i<f.length; i++ )
         * System.out.println( "Zip content #"+i+": "+f[i].getPath() );
         * } catch ( Exception mist ) {
         * }
         */
        processArgs();
        createWidgetFactory();
        if (!isApplet()) {
            try {
                about = new About(getParam("player") != null ? 1000 : 10000);
            } catch (Exception e) {
                about = null;
            }
        }
        View v = createView(getDocument(), getPane());
        // ziemlich doofe Loesung, aber alles andere hat nicht getan :-(
        if (about != null)
            about.toFront();
        String file = getParam("filename");
        getDocument(); // Leeres Dokument erzeugen
        getMeasleManager(); // MeasleManager von Anfang an initialisieren
        if (file != null) {
            Command cmd = new LoadDocumentCommand(getDocument(), file);
            cmd.execute(null);
            Document doc = getDocument();
            if (doc != null) {
                boolean autoStart = getParam("player") != null;
                if (!autoStart && doc.contains(SettingsModel.MODEL_SETTINGS)) {
                    try {
                        SettingsModel sm = (SettingsModel) doc.get(SettingsModel.MODEL_SETTINGS);
                        autoStart = sm.getBoolean(SettingsModel.ATTR_AUTO_START,
                                isApplet() ? true : false);
                    } catch (Exception e) {
                        autoStart = false;
                    }
                }
                if (autoStart) {
                    try {
                        if (about != null)
                            about.setVisible(false);
                    } catch (Exception e) {
                    }
                    RunScriptAction.runScript(v, RunScriptAction.ACTION_RUN);
                }
            }
        }
    }

    public void setTitle(String title) {
        if (mainFrame == null)
            return;
        mainFrame.setTitle(title);
    }

    protected Document createDocument() {
        Document doc = new Document();
        if (base != null)
            doc.setContext(base);
        return doc;
    }

    protected View createView(Document doc, Container pane) {
        boolean presentation = true;
        if (getParam("design") != null)
            presentation = false;
        else if (getParam("filename") == null)
            presentation = false;
        View v = new MainView(doc, presentation);
        if (pane == null)
            setFrame(mainFrame = new MainFrame(v));
        else
            pane.add(v);
        setFrameTitle(null);
        return v;
    }

    protected void processArgs() {
        String[] args = getArgs();

        if (args == null)
            return;

        for (int i = 0; i < args.length; i++) {
            String a = args[i];
            if (a == null || a.length() == 0)
                continue;
            if (a.charAt(0) == '-') {
                switch (a.length()) {
                    case 1: // nur '-' ??
                        break;
                    case 2: // '-' und Optionszeichen
                        processOption(a.charAt(1), null);
                        break;
                    default:
                        try {
                            if (a.charAt(1) == '-') {
                                int j = a.indexOf('=');
                                if (j < 0)
                                    j = a.indexOf(':');
                                if (j < 1)
                                    processOption(a.substring(2), null);
                                else
                                    processOption(a.substring(2, j),
                                            a.substring(j + 1));
                            } else
                                processOption(a.charAt(1), a.substring(2));
                        } catch (Exception ex) {
                            EventLog.out.put(EventLog.WARN, this,
                                    "Malformed option '" + a + "' ignored");
                        }
                }
            } else {
                processArg(a);
            }
        }
    }

    protected void processOption(char opt, String arg) {
        opt = Character.toLowerCase(opt);
        switch (opt) {
            case 'a':
                getParams().setProperty("noantialias", "yes");
                break;
            case 'c':
                getParams().setProperty("country", arg);
                new LocalizedStrings(null, arg);
                break;
            case 'd':
                getParams().setProperty("design", "yes");
                break;
            case 'l':
                try {
                    int n = Integer.parseInt(arg);
                    EventLog.out.setPriorityThreshold(n);
                } catch (Exception ex_e) {
                    EventLog.out.put(EventLog.WARN, this,
                            "Undefined errlog level: " + arg);
                }
                break;
            default:
                EventLog.out.put(EventLog.WARN, this,
                        "Unknown option '" + opt + "'");
                break;
        }
    }

    protected void processOption(String opt, String arg) {
        if ("loglevel".equals(opt))
            processOption('l', arg);
        else if ("country".equals(opt))
            processOption('c', arg);
        else if ("design".equals(opt))
            processOption('d', null);
        else if ("noantialias".equals(opt))
            processOption('a', null);
        else if ("debug".equals(opt))
            getParams().setProperty("debug", "yes");
        else if ("player".equals(opt))
            getParams().setProperty("player", "yes");
        else
            EventLog.out.put(EventLog.WARN, this,
                    "Unknown option '" + opt + "'");
    }

    protected void processArg(String s) {
        if (s == null || s.length() == 0)
            return;
        if (getParam("filename") != null)
            EventLog.out.put(EventLog.WARN, this,
                    "Extra filename '" + s + "' ignored");
        else
            getParams().setProperty("filename", cleanArg(s));
    }

    protected String cleanArg(String s) {
        if (s == null)
            return null;
        if (s.length() > 1)
            if (s.startsWith("\"") && s.endsWith("\""))
                s = s.substring(1, s.length() - 1);
        return s;
    }

    protected int getDefaultEventLogPriority() {
        return EventLog.MSG;
    }
}
