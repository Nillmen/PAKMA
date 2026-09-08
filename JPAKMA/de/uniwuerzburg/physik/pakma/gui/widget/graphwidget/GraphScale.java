package de.uniwuerzburg.physik.pakma.gui.widget.graphwidget;

import java.awt.*;
import java.awt.geom.*;
import java.text.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.util.LocalizedStrings;

/**
 * GraphScale
 *
 * GraphScale repr�sentiert eine Skala (KOS) im Funktionsdiagramm.
 * GraphScale kann beliebig viele Kurven (GraphCurve) besitzen.
 *
 * @author Marion Fey
 * @date August/September 2000
 * zuletzt bearbeitet von Michael Suleder 
 * bearbeitet von Bernhard Gr�hling - Grafikausgabe an �bliche Standards angepasst
 ***/

/* Anmerkungen zur �berarbeitung Mai/Juni 2004:
 * - Hier mu� noch kr�ftig geputzt werden! Aber es ist ein dicker Brocken.
 * - Die augenf�lligsten Erzeuger �berfl�ssiger tempor�rer Objekte sind getilgt;
 *   die Attributnamen werden nun nicht jedesmal neu erzeugt, ebenso die
 *   Zahlenformatierer, etc.
 * - Die update-Methode unternimmt nun deutlich mehr Aufwand um festzustellen,
 *   ob sich Attribute ge�ndert haben oder nicht und ob ein komplettes
 *   Neuzeichnen f�r Skala oder Kurve wirklich n�tig ist.
 * - Irgendwas hier ist auch mit der Spiegelung der y-Achse verbuchselt,
 *   denn in CurvePainter m�ssen die y-Werte ebenfalls nochmal gespiegel werden.
 * - Die Spiegelung der y-Achse l��t sich nun testweise mit Y_FLIP hier und
 *   Y_FIX in den anderen Modulen an-/ausschalten um zu sehen was passiert.
 *   Bislang passiert noch folgendes: die Kurve wird zwar ohne Spiegelung
 *   richtig aufgetragen, aber die Skala ist vom Wertebereich her gespiegelt.
 *   Keine Ahnung wo in den Ged�rmen hier der Bock sitzt.
 * - Da� der Graph bzw. die Skalierung so langsam ist liegt daran, da� in
 *   GraphScale viele �berfl�ssige Dinge ablaufen und das teilweise mehrfach.
 *   Die Methode updateKOS() wird von GraphCurve f�r jeden neuen Punkt
 *   aufgerufen und ist ungl�cklicherweise sehr kostenintensiv, da sie auch die
 *   Skalierung (Ausdehnung der Beschriftung, etc) bestimmt, obwohl dies nur
 *   ein Mal vor dem Neuzeichnen n�tig w�re. Die Bestimmung des Wertebereiches
 *   der Kurve habe ich schon dorthin verschoben, wo sie hingeh�rt: in
 *   GraphCurve. GraphScale m��te nur noch bei Neuzeichnen diesen Wertebereich
 *   abholen und ggf. die Skala neu zeichnen. Dazu w�re allerdings ein komletter
 *   Umbau von GraphScale n�tig.
 * - Das mit dem �berfl�ssigen Spiegeln der y-Werte bleibt jetzt drin...
 */

public class GraphScale {
    private final static boolean DEBUG = false;
    private final static boolean Y_FLIP = true;
    //Pfeillaenge
    protected final static int PFEIL_LAENGE = 15;
     //Pfeilspitze - sollte kleiner/gleich PFEIL_LAENGE sein
    protected final static int PFEIL_SPITZE = 8;
    //Achsenmarkierung
    protected final int STRICH_LAENGE = 5;
    //Rand zum deviceRect
    protected final int RAND_VERSATZ = 5;

    private final static boolean useBoldFont = false;
    
    public final static String ATTR_NAME = "aname";
    
    public final static String ATTR_POS_XACHSE = "posxachse";
    public final static int POS_XACHSE_OBEN = 0;
    public final static int POS_XACHSE_UNTEN = 1;
    public final static int POS_XACHSE_NULLPKT = 2;

    public final static String ATTR_POS_YACHSE = "posyachse";
    public final static int POS_YACHSE_LINKS = 0;
    public final static int POS_YACHSE_RECHTS = 1;
    public final static int POS_YACHSE_NULLPKT = 2;

    public final static String ATTR_SCHRIFT_XACHSE = "schriftxachse";
    public final static int SCHRIFT_XACHSE_OBEN = 0;
    public final static int SCHRIFT_XACHSE_UNTEN = 1;
    
    public final static String ATTR_SCHRIFT_YACHSE = "schriftyachse";
    public final static int SCHRIFT_YACHSE_LINKS = 0;
    public final static int SCHRIFT_YACHSE_RECHTS = 1;
    
    public final static String ATTR_TEXT_XACHSE = "textxachse";
    public final static String ATTR_TEXT_YACHSE = "textyachse";
    
    public final static String ATTR_COLOR_AXIS = "coloraxis";
    public final static String ATTR_COLOR_GRID = "colorgrid";
    public final static String ATTR_COLOR_TEXT = "colortext";
    public final static String ATTR_GRID_ON = "gridon";
    public final static String ATTR_GENTLEGRID_ON = "gentlegridon";
    public final static String ATTR_AUTOMARGIN_ON = "automarginon";
    public final static String ATTR_SHOWMARGINS_ON = "showmarginson";
    public final static String ATTR_SCINOT_ON = "scinoton";
    public final static String ATTR_X_MIN = "xmin";
    public final static String ATTR_X_MAX = "xmax";
    public final static String ATTR_Y_MIN = "ymin";
    public final static String ATTR_Y_MAX = "ymax";
    public final static String ATTR_X_STEP = "xstep";
    public final static String ATTR_Y_STEP = "ystep";
    public final static String ATTR_GRID_WIDTH = "gridwidth";
    public final static String ATTR_GRID_HEIGHT = "gridheight";

    private double x_min=0.0, x_max=0.0;      //mu� 0.0 sein!
    private double y_min=0.0, y_max=0.0;      //mu� 0.0 sein!
    private double yMaxTextWidth = 0.0;
    private double xSchrittweite = 0.0;
    private double ySchrittweite = 0.0;
    private Point2D gridDimension = new Point2D.Double( 10, 10 );

    private int posYAchse = POS_YACHSE_NULLPKT;
    private int posXAchse = POS_XACHSE_NULLPKT;
    private int schriftXAchse = SCHRIFT_XACHSE_UNTEN;
    private int schriftYAchse = SCHRIFT_YACHSE_LINKS;

    private Color achsenFarbe = new Color( 0, 0, 0);
    private Color gitterFarbe = new Color( 0, 0, 0);
    private Color einteilungFarbe = new Color( 0, 0, 0 );

    private boolean grid = false;
    private boolean gridGentle = false;
    private boolean endpunkteAuto = true;
    private boolean scientificNotation = false;
    private boolean notInitialized = true;
    private boolean showMarginalValues = false;
    
    private String textXAchse;
    private String textYAchse;
    private int xpfeillaenge = PFEIL_LAENGE;
    
    private Rectangle coreRect = new Rectangle();

    private GraphWidget diagram = null;
    
    private boolean changed = true;
    
    private int id;
    private String idStr;
    private String attrPosXAchse;
    private String attrPosYAchse;
    private String attrSchriftXAchse;
    private String attrSchriftYAchse;
    private String attrTextXAchse;
    private String attrTextYAchse;
    private String attrAchsenFarbe;
    private String attrGitterFarbe;
    private String attrEinteilungFarbe;
    private String attrGrid;
    private String attrGridGentle;
    private String attrMarginalValues;
    private String attrScientificNotation;
    private String attrAutomargin;
    private String attrXMin;
    private String attrXMax;
    private String attrYMax;
    private String attrYMin;
    private String attrXStep;
    private String attrYStep;
    private String attrGridWidth;
    private String attrGridHeight;
    private String attrP0;
    private String attrP25;    

    private int canvasX = 0, canvasY = 0, canvasWidth = 0, canvasHeight = 0;

    private GraphMath.MinMax tmpMinMax = new GraphMath.MinMax();

    public GraphScale( GraphWidget dia, int id ) {
        setID( id );
        setAchsenFarbe( Color.black );
        setEinteilungFarbe( Color.black );
        setGitterFarbe( Color.gray );
        if ( dia != null )
            setGraphWidget( dia );
    }

    public void setChanged( boolean b ) {
        changed = b;
    }

    public boolean getChanged() {
        return changed;
    }

    public int getID() {
        return id;
    }

    protected void setID( int id ) {
    	this.id = id;
        idStr = GraphWidget.ATTR_SCALES+id+GraphWidget.INFIX;
        attrPosXAchse = idStr+ATTR_POS_XACHSE;
        attrPosYAchse = idStr+ATTR_POS_YACHSE;
        attrSchriftXAchse = idStr+ATTR_SCHRIFT_XACHSE;
        attrSchriftYAchse = idStr+ATTR_SCHRIFT_YACHSE;
        attrTextXAchse = idStr+ATTR_TEXT_XACHSE;
        attrTextYAchse = idStr+ATTR_TEXT_YACHSE;
        attrAchsenFarbe = idStr+ATTR_COLOR_AXIS;
        attrGitterFarbe = idStr+ATTR_COLOR_GRID;
        attrEinteilungFarbe = idStr+ATTR_COLOR_TEXT;
        attrGrid = idStr+ATTR_GRID_ON;
        attrGridGentle = idStr+ATTR_GENTLEGRID_ON;
        attrMarginalValues = idStr+ATTR_SHOWMARGINS_ON;
        attrScientificNotation = idStr+ATTR_SCINOT_ON;
        attrAutomargin = idStr+ATTR_AUTOMARGIN_ON;
        attrXMin = idStr+ATTR_X_MIN;
        attrXMax = idStr+ATTR_X_MAX;
        attrYMax = idStr+ATTR_Y_MAX;
        attrYMin = idStr+ATTR_Y_MIN;
        attrGridWidth = idStr+ATTR_GRID_WIDTH;
        attrGridHeight = idStr+ATTR_GRID_HEIGHT;
        attrXStep = idStr+ATTR_X_STEP;
        attrYStep = idStr+ATTR_Y_STEP;
        attrP0 = WidgetModel.TEMP_PREFIX+idStr+"p0";
        attrP25 = WidgetModel.TEMP_PREFIX+idStr+"p25";
    }

    public final int getX() {
        return canvasX;
    }

    public final int getY() {
        return canvasY;
    }
    
    public final int getWidth() {
        return canvasWidth;
    }

    public final int getHeight() {
        return canvasHeight;
    }

    public void setBounds( int x, int y, int w, int h ) {
        boolean update = endpunkteAuto || getX()!=x || getY()!=y || getWidth()!=w || getHeight()!=h;
        canvasX = x; canvasY = y; canvasWidth = w; canvasHeight = h;
        if ( update )
            updateCoreRect();
    }

    /**
     * Macht die Skala mit ihrem Diagramm bekannt.
     **/
    public void setGraphWidget( GraphWidget dia ) {
        diagram = dia;
        setBounds( 0, 0, dia.getWidth(), dia.getHeight() );
    }

    /**
     * Gibt das Diagramm (GraphWidget) dieser Skala zurueck.
     **/
    public GraphWidget getGraphWidget() {
        return diagram;
    }

    /**
     * Weist der Skala die Daten aus den Model-Eintr�gen zu.
     **/
    protected boolean update() {
        boolean changed = false;
    	WidgetModel model = diagram.getModel();
    	//Achsen:
    	int i1 = model.getInt( attrPosXAchse );
        int i2 = model.getInt( attrPosYAchse );
        int i3 = model.getInt( attrSchriftXAchse );
        int i4 = model.getInt( attrSchriftYAchse );
        if ( i1!=posXAchse || i2!=posYAchse || i3!=schriftXAchse || i4!=schriftYAchse ) {
            posXAchse = i1;
            posYAchse = i2;
            schriftXAchse = i3;
            schriftYAchse = i4;
            notInitialized = true;
            if ( DEBUG )
                System.out.println( "update: S1" );
            changed = true;
        }
        //Achsentext:
        String old_s1 = textXAchse, old_s2 = textYAchse;
        textXAchse = model.getString( attrTextXAchse );
        textYAchse = model.getString( attrTextYAchse );
        if ( old_s1!=textXAchse || old_s2!=textYAchse ) {
            if ( DEBUG )
                System.out.println( "update: S2" );
            changed = true;
        }
        //Farben:
        Color old_c1 = achsenFarbe, old_c2 = gitterFarbe, old_c3 = einteilungFarbe;
        achsenFarbe = model.getColor( attrAchsenFarbe, Color.black );
        gitterFarbe = model.getColor( attrGitterFarbe, Color.black );
        einteilungFarbe = model.getColor( attrEinteilungFarbe, Color.black );
        if ( old_c1!=achsenFarbe || old_c2!=gitterFarbe || old_c3!=einteilungFarbe ) {
            if ( DEBUG )
                System.out.println( "update: S3" );
            changed = true;
        }
        //Schalter:
        boolean old_b1 = grid, old_b2 = gridGentle, old_b3 = showMarginalValues, old_b4 = scientificNotation;
        grid = model.getBoolean( attrGrid );
        gridGentle = model.getBoolean( attrGridGentle );
        showMarginalValues = model.getBoolean( attrMarginalValues );
        scientificNotation = model.getBoolean( attrScientificNotation );
        if ( old_b1!=grid || old_b2!=gridGentle || old_b3!=showMarginalValues || old_b4!=scientificNotation ) {
            if ( DEBUG )
                System.out.println( "update: S4" );
            changed = true;
        }
        boolean b = model.getBoolean( attrAutomargin );
        if ( b!=endpunkteAuto ) {
            endpunkteAuto = b;
            notInitialized = true;
        }
        //Achsenendpunkte:
        if ( !endpunkteAuto ) {
            //Diese beiden sind vertauscht, wg. Spiegelung der y-Achse:
            if ( Y_FLIP ) {
                double xmi = model.getDouble( attrXMin );
                double xma = model.getDouble( attrXMax );
                double ymi = - model.getDouble( attrYMax );
                double yma = - model.getDouble( attrYMin );
                setEndpunkte( xmi, xma, ymi, yma );
            } else {
                setEndpunkte( model.getDouble( attrXMin ),
                              model.getDouble( attrXMax ),
                              model.getDouble( attrYMin ),
                              model.getDouble( attrYMax ) );
            }
        }
        //Gitterweite:
        if ( !gridGentle ) {
            double dx = model.getDouble( attrGridWidth );
            double dy = model.getDouble( attrGridHeight );
            setGridDimension( dx, dy );
        }
        // zeichnet Skala am Anfang, wenn sie manuelle Einstellung hat:
        if ( !endpunkteAuto && notInitialized ) {
            notInitialized = false;
            if ( updateCoreRect() ) {
                if ( DEBUG )
                    System.out.println( "update: S5" );
                changed = true;
            }
        }

        // Ein "Hack" um die Skalierung auf Bildschirmkoordinaten umrechnen zu
        // koennen, wenn man nur das Model zur Verfuegung hat:
        Point2D pZero = new Point2D.Double( 0.0, 0.0 );
        pZero = getScaledPoint( pZero );
        pZero.setLocation( pZero.getX()+diagram.getX(), pZero.getY()+diagram.getY() );
        Point2D p25 = new Point2D.Double( 25.0, 25.0 );
        p25 = getScaledPoint( p25 );
        p25.setLocation( p25.getX()+diagram.getX(), p25.getY()+diagram.getY() );
        model.putSilent( attrP0, pZero ); 
        model.putSilent( attrP25, p25 );

        if ( DEBUG )
            System.out.println( "GraphScale.update(): changed="+changed );
        return changed;
    }

    /**
     * Dann - und nur dann - wenn alle Kurven, die zu dieser
     * Skala geh�ren leer sind, Skala zuruecksetzen.
     **/
    public void clear() {
        setChanged( true );
        if ( !endpunkteAuto )
            return;
    	boolean b = true;
        for ( int i=0; i<GraphWidget.NUMBER_OF_CURVES; i++ ) {
            if ( diagram.curves[i]!=null && diagram.curves[i].getScale()==this ) {
                b = b && diagram.curves[i].isEmpty();
            }
        }
        if ( b ) {
            x_min=0.0;
            x_max=0.0;
            y_min=0.0;
            y_max=0.0;
        }
    }
    
    /**
     * Streckungsfaktor der x-Achse
     **/
    public double getXScale() {
        try {
            return (diagram.getCoreWidth())/(x_max-x_min);
        } catch( ArithmeticException e ) {
            return 1.0;
        }
    }

    /**
     * Streckungsfaktor der y-Achse
     **/
    public double getYScale() {
        try {
            return (diagram.getCoreHeight())/(y_max-y_min);
        } catch( ArithmeticException e ) {
            return 1.0;
        }
    }

    /**
     * Ermittelt den Wert, um den das gesamte Schaubild in x-Richtung
     * verschoben werden muss, um im angezeigten Bereich zu liegen.
     **/
    public double getXTrans() {
        return diagram.getCoreX() - x_min * getXScale();
    }

    /**
     * Ermittelt den Wert, um den das gesamte Schaubild in y-Richtung
     * verschoben werden muss, um im angezeigten Bereich zu liegen.
     **/
    public double getYTrans() {
        return diagram.getCoreY() - y_min * getYScale();
    }

    /**
     * Passt den uebergebenen Punkt gemaess der aktuellen Skalierung an und
     * gibt ihn zurueck.
     **/
    public Point2D getScaledPoint( Point2D pt ) {
        if ( Y_FLIP ) {
            return new Point2D.Double( (int)(getXScale()*pt.getX()+getXTrans()),
                                       (int)(getYScale()*pt.getY()+getYTrans()) );
        } else {
            double xstretch = getXScale();
            double x = pt.getX()*xstretch + (diagram.getCoreX() - x_min*xstretch);
            double ystretch = getYScale();
            double y = -pt.getY()*ystretch + (diagram.getCoreY() - y_min*ystretch);
            return new Point2D.Double( x, y );
        }
    }

    public double scaleX( double x ) {
        double stretch = getXScale();
        return x*stretch + (diagram.getCoreX() - x_min*stretch);
    }
    
    public double scaleY( double y ) {
        double stretch = getYScale();
        return y*stretch + (diagram.getCoreY() - y_min*stretch);
    }
    
    /**
     * Berechnet die Skalierung neu, nachdem ein neuer Messwert hinzukommt.
     * (Berechnet x_min, x_max und y_min, y_max). Falls init=true (erstes
     * Wertepaar), wird das KOS initialisiert. Der R�ckgabewert ist true,
     * wenn sich die Skalierung geaendert hat.
     **/
    public boolean updateKOS( Point2D pt ) {
        boolean b = false;
        if ( notInitialized || endpunkteAuto ) {
            int x_exp, y_exp;
            if ( endpunkteAuto ) {
                if ( notInitialized ) {
                    x_min = GraphMath.beginOfAxis( pt.getX() );
                    x_max = GraphMath.endOfAxis( pt.getX() );
                    y_min = GraphMath.beginOfAxis( pt.getY() );
                    y_max = GraphMath.endOfAxis( pt.getY() );
                    notInitialized = false;
                    b = true;
                } else {
                    if ( (double)pt.getX() < x_min ) {
                        x_min = GraphMath.beginOfAxis( pt.getX() );
                        b = true;
                    } else if ( (double)pt.getX() > x_max ) {
                        x_max = GraphMath.endOfAxis( pt.getX() );
                        b = true;
                    }
                    if ( (double)pt.getY() < y_min ) {
                        y_min = GraphMath.beginOfAxis( pt.getY() );
                        b = true;
                    } else if( (double)pt.getY() > y_max ) {
                        y_max = GraphMath.endOfAxis( pt.getY() );
                        b = true;
                    }
                    if ( b ) {
                        GraphMath.minmax( x_min, x_max, tmpMinMax );
                        x_min = tmpMinMax.min;
                        x_max = tmpMinMax.max;
                        GraphMath.minmax( y_min, y_max, tmpMinMax );
                        y_min =  tmpMinMax.min;
                        y_max =  tmpMinMax.max;
                        // Null-Linie soll immer eingeschlossen sein.
                        if ( y_min > 0.0 )
                            y_min = 0.0;
                        if ( y_max < 0.0 )
                            y_max = 0.0;
                    }
                }
            }
        }
        if ( b )
            setChanged( true );
        return b;
    }

    public void paintGraphScale( Graphics2D g2d ) {
        int x1, x2, y1, y2;
        Dimension tdim;
        int tx, ty;
        // Schrift fett:
        if ( useBoldFont )
            g2d.setFont( g2d.getFont().deriveFont( Font.BOLD ) );
        // zeichnet Teilstriche, Beschriftung und Gitter:
        if ( grid )
            zeichneGitter( g2d );
        zeichneEinteilung( g2d );
    	// zeichnet x-Achse mit Pfeil und Text:
        g2d.setColor( achsenFarbe );
        tdim = getTextBounds( g2d, textXAchse );
        if ( tdim.width > PFEIL_LAENGE )
            xpfeillaenge = tdim.width;
        else xpfeillaenge = PFEIL_LAENGE;
        x1 = (int)(getXScale()*x_min + getXTrans());
        x2 = (int)(getXScale()*x_max + getXTrans());
        y1 = (int)getYPosXAchse();
        y2 = (int)getYPosXAchse();
        g2d.drawLine( x1, y1, x2 + xpfeillaenge, y2 );
        g2d.drawLine( x2+xpfeillaenge, y2,
                      x2+xpfeillaenge-PFEIL_SPITZE, y2+PFEIL_SPITZE/2 );
        g2d.drawLine( x2+xpfeillaenge, y2,
                      x2+xpfeillaenge-PFEIL_SPITZE, y2-PFEIL_SPITZE/2 );
        tx = x2 + xpfeillaenge - tdim.width + RAND_VERSATZ - 1;
        if ( tx < x2 )
            tx = x2;
        if ( schriftXAchse == SCHRIFT_XACHSE_OBEN )
            ty = y2 - STRICH_LAENGE;
        else
            ty = y2 + tdim.height - 3;
        g2d.drawString( textXAchse, tx , ty );
    	// zeichnet y-Achse mit Pfeil und Text:
        x1 = (int)getXPosYAchse();
        x2 = (int)getXPosYAchse();
        y1 = (int)(getYScale() * y_min + getYTrans());
        y2 = (int)(getYScale() * y_max + getYTrans());
        g2d.drawLine( x1, y1-PFEIL_LAENGE, x2, y2 );
        g2d.drawLine( x1, y1-PFEIL_LAENGE,
                      x1-PFEIL_SPITZE/2, y1-PFEIL_LAENGE+PFEIL_SPITZE );
        g2d.drawLine( x1, y1-PFEIL_LAENGE,
                      x1+PFEIL_SPITZE/2, y1-PFEIL_LAENGE+PFEIL_SPITZE );
        tdim = getTextBounds( g2d, textYAchse );
        ty = y1 - tdim.height / 2 - 2;
        if ( schriftYAchse == SCHRIFT_YACHSE_RECHTS )
            tx = x1 + STRICH_LAENGE;
        else
            tx = x1 - tdim.width - STRICH_LAENGE;
        if ( tx < 1 )
            tx = 1;
        g2d.drawString( textYAchse, tx, ty );
    }

    /**
     * Zeichnet das Gitter
     **/
    private void zeichneGitter( Graphics g ) {
        int x_exp = 0;
        int y_exp = 0;
        //Berechnung von x_exp:
        if ( Math.abs( x_max )>Math.abs( x_min ) && x_max!=0.0 )
            x_exp = (int)GraphMath.exponent( x_max );
        else if ( x_min!=0.0 )
            x_exp = (int)GraphMath.exponent( x_min );
        //Berechnung von y_exp:
        if ( Math.abs( y_min )>Math.abs( y_max ) && y_min!=0.0 )
            y_exp = (int)GraphMath.exponent( y_min );
        else if ( y_max!=0.0 )
            y_exp = (int)GraphMath.exponent( y_max );
        //Bestimmung der Schrittweiten:
        double dx = gridDimension.getX();
        double dy = gridDimension.getY();
        double sx = getXTrans();
        double sy = getYTrans();
        if ( gridGentle )
            dx = dx * Math.pow( 10.0, x_exp - 1 );
        if ( gridGentle )
            dy = dy * Math.pow( 10.0, y_exp - 1 );
        dx = getXScale() * dx;
        dy = getYScale() * dy;
        Rectangle r = diagram.getCoreRect();
        g.setColor( gitterFarbe );
        //x-Gitter zeichnen:
        if ( dx > 4.0 ) {
            for ( double d=sx; d<=r.getX()+r.getWidth(); d+=dx )
                g.drawLine( (int)d, (int)r.getY(),
                            (int)d, (int)(r.getY()+r.getHeight()) );
            for ( double d=sx; d>=r.getX(); d-=dx )
                g.drawLine( (int)d, (int)r.getY(),
                            (int)d, (int)(r.getY()+r.getHeight()) );
        }
        //y-Gitter zeichnen:
        if ( dy > 4.0 ) {
            for ( double d=sy; d<=r.getY()+r.getHeight(); d+=dy )
                g.drawLine( (int)r.getX(), (int)d,
                            (int)(r.getX()+r.getWidth()), (int)d );
            for ( double d=sy; d>=r.getY(); d-=dy )
                g.drawLine( (int)r.getX(), (int)d,
                            (int)(r.getX()+r.getWidth()), (int)d );
        }
    }

    /**
     * Zeichnet die Teilstriche, f�gt Beschriftung hinzu
     **/
    private void zeichneEinteilung( Graphics g ) {
        int x_exp = 0;
        int y_exp = 0;
        //zuruecksetzen von yMaxTextWidth
        yMaxTextWidth = 0;
        //Berechnung von x_exp:
        if ( Math.abs( x_max )>Math.abs( x_min ) && x_max!=0.0 )
            x_exp = (int)GraphMath.exponent( x_max );
        else if ( x_min!=0.0 )
            x_exp = (int)GraphMath.exponent( x_min );
        //Berechnung von y_exp:
        if ( Math.abs( y_min )>Math.abs( y_max ) && y_min!=0.0 )
            y_exp = (int)GraphMath.exponent( y_min );
        else if ( y_max!=0.0 )
            y_exp = (int)GraphMath.exponent( y_max );
        //Bestimmung der Schrittweiten:
        double dx = getXSchrittweite( x_exp );
        double dy = getYSchrittweite( y_exp );
        double mx = Math.pow( 10, x_exp );
        double my = Math.pow( 10, y_exp );
        //Zeichnen der Teilstriche fuer die x-Achse:
        for ( double d=0.0; d<=x_max; d += dx*mx )
            if ( d>=x_min )
                zeichneXTeilstrich( d, g, true );
        for ( double d=0.0; d>=x_min; d -= dx*mx )
            if ( d<=x_max )
                zeichneXTeilstrich( d, g, true );
        //Zeichnen der Teilstriche fuer die y-Achse:
        for ( double d=0.0; d<=y_max; d+=dy*my )
            if ( d>=y_min )
                zeichneYTeilstrich( d, g, true );
        for ( double d=0.0; d>=y_min; d-=dy*my )
            if ( d<=y_max )
                zeichneYTeilstrich( d, g, true );
        //Teilstriche ganz links und ganz rechts (x-Achse):
        zeichneXTeilstrich( x_min, g, showMarginalValues );
        zeichneXTeilstrich( x_max, g, showMarginalValues );
        //Teilstriche ganz oben und ganz unten (y-Achse):
        zeichneYTeilstrich( y_min, g, showMarginalValues );
        zeichneYTeilstrich( y_max, g, showMarginalValues );
    }

    /**
     * Zeichnet Einteilungsstrich und Zahlenwert f�r den Messwert d an die
     * x-Achse.  Das boolesche Argument b entscheidet, ob der Zahlenwert
     * geschrieben wird oder nicht.
     **/
    private void zeichneXTeilstrich( double d, Graphics g, boolean b ) {
        //Einteilungsstrich:
        int l = STRICH_LAENGE;
        if ( schriftXAchse==SCHRIFT_XACHSE_UNTEN )
            l = -l;
        int x = (int)(getXScale()*d + getXTrans());
        int y = (int)getYPosXAchse();
        g.setColor( achsenFarbe );
        g.drawLine( x, y, x, y-l );
        //Beschriftung:
        g.setColor( einteilungFarbe );
        if ( b ) {
            String s = numberFormat( d );
            Point p = calculateSchriftXAchse( g, s );
            g.drawString( s, x + (int)p.getX(), y + (int)p.getY() );
        }
    }

    /**
     * Zeichnet Einteilungsstrich und Zahlenwert f�r den Messwert d an die
     * y-Achse.  Das boolesche Argument b entscheidet, ob der Zahlenwert
     * geschrieben wird oder nicht.
     **/
    private void zeichneYTeilstrich( double d, Graphics g, boolean b ) {
        //Einteilungsstrich:
        int l = STRICH_LAENGE;
        if ( schriftYAchse==SCHRIFT_YACHSE_RECHTS )
            l = -l;
        int x = (int)getXPosYAchse();
        int y = (int)(getYScale()*d + getYTrans());
        g.setColor( achsenFarbe );
        g.drawLine( x, y, x-l, y );
        //Beschriftung:
        g.setColor( einteilungFarbe );
        if ( b ) {
            if ( Y_FLIP )
                d = -d;  //Beachte: Spiegelung der y-Achse!
            String s = numberFormat( d );
            if ( s.equals( "-0" ) )
                s = "0";
            Point p = calculateSchriftYAchse( g, s );
            g.drawString( s, x + (int)p.getX(), y + (int)p.getY() );
        }
    }

    /**
     * Berechnet die Groesse des core-Rechtecks.  Das core-Rechteck ist das
     * Rechteck, in dem der Graph liegt, d.h. device-Rechteck abzueglich
     * Raender fuer Beschriftung, Achsenpfeile etc.
     *
     * Ich habe den Eindruck, dass updateCoreRect() seltsamerweise 2-mal
     * hintereinander aufgerufen wird, auch wenn nur eine Skala anwesend ist!?
     **/
    private boolean updateCoreRect() {
        Graphics2D g2d = diagram==null?null:diagram.getGraphicsForScale( id );
        return updateCoreRect( g2d );
    }

    private boolean updateCoreRect( Graphics2D g2d ) {
        int leftIndent=0, rightIndent=0, topIndent=0, bottomIndent=0;
        int hoehe;
        //linker Rand:
        //linkeste Zahl an der x-Achse
        leftIndent = (int)(getTextBounds( null, numberFormat(x_min)).getWidth() )/2;
        if ( ((posYAchse == POS_YACHSE_LINKS)
              || ((posYAchse == POS_YACHSE_NULLPKT) && (x_min >= 0.0)) )
             && (schriftYAchse == SCHRIFT_YACHSE_LINKS)
             && ((yMaxTextWidth + STRICH_LAENGE + 5) > leftIndent) )
            //breiteste Zahl an der y-Achse
            leftIndent = (int)(yMaxTextWidth + STRICH_LAENGE + 5);
        leftIndent += RAND_VERSATZ;
        //rechter Rand:
        //rechteste Zahl an der x-Achse
        rightIndent = (int)(getTextBounds( g2d, numberFormat( x_max )).getWidth() )/2;
        if ( xpfeillaenge > rightIndent )
            rightIndent = xpfeillaenge;   //Pfeilspitze rechts
        if ( ((posYAchse == POS_YACHSE_RECHTS)
              || ((posYAchse == POS_YACHSE_NULLPKT) && (x_max <= 0.0)))
             && (schriftYAchse == SCHRIFT_YACHSE_RECHTS)
             && ((yMaxTextWidth + STRICH_LAENGE + 5) > rightIndent) )
            //breiteste Zahl an der y-Achse
            rightIndent = (int)(yMaxTextWidth + STRICH_LAENGE + 5);
        rightIndent += RAND_VERSATZ;
        //oberer Rand:
        hoehe = (int)(getTextBounds( g2d, numberFormat( y_min )).getHeight() );
        topIndent =  hoehe / 2; //oberste Zahl an der y-Achse
        if ( PFEIL_LAENGE > topIndent )
            topIndent = PFEIL_LAENGE;  //Pfeilspitze oben
        if ( Y_FLIP )
            //Beachte: Spiegelung der y-Achse!
            if ( ((posXAchse == POS_XACHSE_OBEN)
                  || ((posXAchse == POS_XACHSE_NULLPKT) && (-y_min >= 0.0)))
                 && (schriftXAchse == SCHRIFT_XACHSE_OBEN)
                 && ((hoehe + STRICH_LAENGE) > topIndent) )
                topIndent = hoehe + STRICH_LAENGE;  //hoechste Zahl an der x-Achse
        else
            if ( (posXAchse==POS_XACHSE_OBEN
                  || (posXAchse==POS_XACHSE_NULLPKT && y_min>=0.0))
                 && schriftXAchse==SCHRIFT_XACHSE_OBEN
                 && (hoehe+STRICH_LAENGE)>topIndent )
                topIndent = hoehe + STRICH_LAENGE;  //hoechste Zahl an der x-Achse        
        topIndent += RAND_VERSATZ;

        //unterer Rand:
        hoehe = (int)(getTextBounds( g2d, numberFormat( y_max )).getHeight() );
        bottomIndent = hoehe / 2; //unterste Zahl an der y-Achse
        if ( Y_FLIP )
            //Beachte: Spiegelung der y-Achse!
            if ( ((posXAchse == POS_XACHSE_UNTEN)
                  || ((posXAchse == POS_XACHSE_NULLPKT) && (-y_max >= 0.0)))
                 && (schriftXAchse == SCHRIFT_XACHSE_UNTEN)
                 && ((hoehe + STRICH_LAENGE) > bottomIndent))
                bottomIndent = hoehe + STRICH_LAENGE; //hoechste Z. an d. x-Achse
        else
            if ( (posXAchse==POS_XACHSE_UNTEN
                  || (posXAchse==POS_XACHSE_NULLPKT && y_max>=0.0))
                 && schriftXAchse==SCHRIFT_XACHSE_UNTEN
                 && (hoehe+STRICH_LAENGE)>bottomIndent )
                bottomIndent = hoehe + STRICH_LAENGE; //hoechste Z. an d. x-Achse
        bottomIndent += RAND_VERSATZ;
        
        int crX = (int)leftIndent;
        int crY = (int)topIndent;
        int crW = (int)getWidth()-(leftIndent+rightIndent);
        int crH = (int)getHeight() - (topIndent+bottomIndent);
        boolean changed = (crX!=coreRect.getX() || crY!=coreRect.getY()
                           || crW!=coreRect.getWidth() || crH!=coreRect.getHeight());
        coreRect.setBounds( crX, crY, crW, crH );

        if ( DEBUG ) {
            System.out.println( "updateCoreRect: CoreRect: "+coreRect.getX()+", "+coreRect.getY()
                                +" - "+(coreRect.getX()+coreRect.getWidth())
                                +", "+(coreRect.getY()+coreRect.getHeight()) );
            System.out.println( "updateCoreRect: changed="+changed );
        }
        diagram.updateCoreRect( this );

        return changed;
    }

    /**
     * berechnet die Position, an die die x-Achse gezeichnet wird
     **/
    private double getYPosXAchse() {
        double xpos = 0.0;

        if ( posXAchse == POS_XACHSE_NULLPKT ) {
            //System.out.println( "GraphScale.getYPosXAchse: y_min="+y_min+" y_max="+y_max );	
            if ( y_min>0.0 )
                xpos =  getYScale() * y_min + getYTrans();
            else if ( y_max<0.0 )
                xpos =  getYScale() * y_max + getYTrans();
            else
                xpos = getYTrans();
        }
        if ( posXAchse == POS_XACHSE_OBEN )
            xpos = getYScale() * y_min + getYTrans();
        if ( posXAchse == POS_XACHSE_UNTEN )
            xpos = getYScale() * y_max + getYTrans();

        return xpos;
    }

    /**
     * berechnet die Position, an die die y-Achse gezeichnet wird
     **/
    private double getXPosYAchse() {
        double ypos = 0.0;

        if ( posYAchse == POS_YACHSE_NULLPKT ) {
            if( x_min>0.0 )
                ypos = getXScale() * x_min + getXTrans();
            else if ( x_max<0.0 )
                ypos = getXScale() * x_max + getXTrans();
            else
                ypos = getXTrans();
        }
        if ( posYAchse == POS_YACHSE_LINKS )
            ypos = getXScale() * x_min + getXTrans();
        else if ( posYAchse == POS_YACHSE_RECHTS )
            ypos = getXScale() * x_max + getXTrans();

        return ypos;
    }

    /**
     * berechnet die relative Position, an die die Schrift der x-Achse
     * gezeichnet wird
     **/
    private Point calculateSchriftXAchse( Graphics g, String s ) {
        double w = getTextBounds( g, s ).getWidth();
        double h = getTextBounds( g, s ).getHeight();
        double posX = - w / 2;
        double posY;
        if ( schriftXAchse == SCHRIFT_XACHSE_OBEN )
            posY = -STRICH_LAENGE - 2;
        else
            posY = h + STRICH_LAENGE;
        return new Point( (int) posX, (int) posY );
    }

    /**
     * berechnet die relative Position, an die die Schrift der y-Achse
     * gezeichnet wird
     **/
    private Point calculateSchriftYAchse( Graphics g, String s ) {
        double posX, posY;
        double w = getTextBounds( g, s ).getWidth();
        double h = getTextBounds( g, s ).getHeight();
        if ( w > yMaxTextWidth )
            yMaxTextWidth = w;
        posY = h / 3;
        if ( schriftYAchse == SCHRIFT_YACHSE_LINKS )
            posX = - w - STRICH_LAENGE - 2;
        else
            posX = STRICH_LAENGE + 2;
        return new Point( (int)posX, (int)posY );
    }

    /**
     * Berechnet eine guenstige Schrittweite (Mantisse) fuer die
     * x-Achsenbeschriftung. Betrifft nur die BESCHRIFTUNG. Wenn
     * xSchrittweite <= 0.0 ist, dann wird die Schrittweite automatisch
     * berechnet. Hier koennte noch die Schriftgroesse beruecksichtigt werden!
     **/
    private double getXSchrittweite( int exp ) {
    	//manuell:
        if (!endpunkteAuto) {
            double d = diagram.getModel().getDouble( attrXStep );
            if ( d>0.0 )
                return d / Math.pow( 10, exp );
        }
    	//automatisch:
        if ( xSchrittweite <= 0.0 ) {
            int i = (int)((x_max - x_min) / (0.5 * Math.pow( 10, exp )));
            if ( i>10 )
                return 2.0;
            else if( i<=5 )
                return 0.5;
            else
                return 1.0;
        } else
            return xSchrittweite;
    }

    /**
     * Setzt die Schrittweite der x-Achsenbeschriftung. Wenn <= 0.0 gesetzt
     * wird, dann wird die Schrittweite automatisch berechnet.
     **/
    public void setXSchrittweite( double d ) {
        xSchrittweite = d;
    }

    /**
     * Gibt die Schrittweite der x-Achsenbeschriftung zurueck. Wenn <= 0.0
     * ist, dann wird die Schrittweite automatisch berechnet.
     **/
    public double getXSchrittweite() {
        return xSchrittweite;
    }

    /**
     * Berechnet eine guenstige Schrittweite (Mantisse) fuer die
     * y-Achsenbeschriftung. Betrifft nur die BESCHRIFTUNG. Wenn
     * ySchrittweite <= 0.0 ist, dann wird die Schrittweite automatisch
     * berechnet. Hier koennte noch die Schriftgroesse beruecksichtigt
     * werden!
     **/
    private double getYSchrittweite( int exp ) {
    	//manuell:
    	if (!endpunkteAuto) {
            double d = diagram.getModel().getDouble( attrYStep );
            if ( d>0.0 )
                return d / Math.pow( 10, exp );
        }
    	//automatisch:
        if ( ySchrittweite <= 0.0 ) {
            int i = (int)((y_max - y_min) / (0.5 * Math.pow( 10, exp )));
            if ( i>10 )
                return 2;
            else if( i<=5 )
                return 0.5;
            else
                return 1;
        } else
            return ySchrittweite;
    }

    /**
     * Setzt die Schrittweite der x-Achsenbeschriftung. Wenn <= 0.0 gesetzt
     * wird, dann wird die Schrittweite automatisch berechnet.
     **/
    public void setYSchrittweite( double d ) {
        ySchrittweite = d;
    }

    /**
     * Gibt die Schrittweite der x-Achsenbeschriftung zurueck. Wenn <= 0.0
     * ist, dann wird die Schrittweite automatisch berechnet.
     **/
    public double getYSchrittweite() {
        return ySchrittweite;
    }

    /**
     * setzt die x-Achse nach oben, unten oder in den Nullpunkt
     **/
    public void setPosXAchse( int j ) {
        if ( j==POS_XACHSE_OBEN || j==POS_XACHSE_UNTEN || j==POS_YACHSE_NULLPKT )
            posXAchse = j;
        else
            posXAchse = POS_XACHSE_UNTEN;
    }

    /**
     * setzt die y-Achse nach links, rechts oder in den Nullpunkt
     **/
    public void setPosYAchse( int j ) {
        if ( j==POS_YACHSE_LINKS || j==POS_YACHSE_RECHTS || j==POS_YACHSE_NULLPKT )
            posYAchse = j;
        else
            posYAchse = POS_YACHSE_LINKS;
    }

    /**
     * setzt die Schrift der x-Achse nach oben oder unten
     **/
    public void setSchriftXAchse( int j ) {
        if ( j==SCHRIFT_XACHSE_OBEN || j==SCHRIFT_XACHSE_UNTEN )
            schriftXAchse = j;
        else
            schriftXAchse = SCHRIFT_XACHSE_UNTEN;
    }

    /**
     * setzt die Schrift der y-Achse nach links oder rechts
     **/
    public void setSchriftYAchse( int j ) {
        if ( j==SCHRIFT_YACHSE_LINKS || j==SCHRIFT_YACHSE_RECHTS )
            schriftYAchse = j;
        else
            schriftYAchse = SCHRIFT_YACHSE_LINKS;
    }

    private final static Dimension NULL_DIM = new Dimension( 0, 0 );

    /**
     * Berechnet H�he und Breite eines Strings.
     **/
    private Dimension getTextBounds( Graphics g, String s ) {
        if ( g==null )
            return NULL_DIM;
        FontMetrics fm = g.getFontMetrics();
        int w = fm.stringWidth( s );
        int h = (int)fm.getLineMetrics( s, g ).getHeight();
        return new Dimension( w, h );
    }

    private final static NumberFormat f1 = new DecimalFormat( "###,###,###.########" );
    private final static NumberFormat f2 = new DecimalFormat( "0.0E0###" );
    {
        f2.setMinimumFractionDigits( 1 );
        f2.setMaximumFractionDigits( 1 );
        f2.setMinimumIntegerDigits( 1 );
        f2.setMaximumIntegerDigits( 1 );
    }
    
    private String numberFormat( double d ) {
        return scientificNotation?f2.format( d ):f1.format( d );
    }

    /**
     * Schaltet das Gitter ein oder aus.
     **/
    public void setGrid( boolean b ) {
        grid = b;
    }

    /**
     * Schaltet das intelligente Gitter ein oder aus.
     **/
    public void setGentleGrid( boolean b ) {
        gridGentle = b;
        if ( b )
            grid = b;
    }

    /**
     * Gibt an, ob das Gitter eingeschaltet ist oder nicht.
     **/
    public boolean getGrid() {
        return grid;
    }

    /**
     * Gibt an, ob das intelligente Gitter eingeschaltet ist oder nicht.
     **/
    public boolean getGentleGrid() {
        return gridGentle;
    }

    /**
     * Schaltet Scientific Notation ein oder aus.
     **/
    public void setScientificNotation( boolean b ) {
        scientificNotation = b;
    }

    /**
     * Gibt an, ob Scientific Notation ein oder ausgeschaltet ist.
     **/
    public boolean getScientificNotation() {
        return scientificNotation;
    }

    /**
     * Setzt die Groesse des Gitters
     **/
    public void setGridDimension( Point2D dim ) {
        gridDimension = dim;
    }
    
    /**
     * Setzt die Groesse des Gitters
     **/
    public void setGridDimension( double dx, double dy ) {
        gridDimension = new Point2D.Double( dx, dy );
    }

    /**
     * Gibt die Groesse des Gitters zurueck
     **/
    public Point2D getGridDimension() {
        return gridDimension;
    }

    /**
     * Schaltet die manuelle Festlegung der Achsenendpunkte ein oder aus
     **/
    public void setEndpunkteAuto( boolean b ){
        endpunkteAuto = b;
    }

    /**
     * Setzt bei Einstellung manuell die Achsenendpunkte fest.
     * Nur wirksam, wenn setEndpunkteAuto( false ) gesetzt wurde.
     **/
    public void setEndpunkte( double xMin, double xMax, double yMin, double yMax ) {
        if ( endpunkteAuto )
            return;
        if ( xMin==x_min && xMax==x_max && yMin==y_min && yMax==y_max )
            return;
        x_min = xMin;
        x_max = xMax;
        y_min = yMin;
        y_max = yMax;
        updateCoreRect();
    }
    
    /**
     * Legt die Farbe der Achsen fest.
     **/
    public void setAchsenFarbe( Color c ) {
        if ( c!=null )
            achsenFarbe = c;
    }

    /**
     * Legt die Farbe der Teilstriche fest.
     **/
    public void setEinteilungFarbe( Color c ) {
        if ( c!=null )
            einteilungFarbe = c;
    }

    /**
     * Legt die Farbe des Gitters fest.
     **/
    public void setGitterFarbe( Color c ) {
        if ( c!=null )
            gitterFarbe = c;
    }

    /**
     * Gibt die Farbe der Achsen zur�ck.
     **/
    public Color getAchsenFarbe() {
        return achsenFarbe;
    }

    /**
     * Gibt die Farbe der Teilstriche zur�ck.
     **/
    public Color getEinteilungFarbe() {
        return einteilungFarbe;
    }

    /**
     * Gibt die Farbe des Gitters zur�ck.
     **/
    public Color getGitterFarbe() {
        return gitterFarbe;
    }

    /**
     * Gibt ein Rectangle-Objekt zurueck, das identisch mit coreRect ist.
     **/
    public Rectangle getCoreRect() {
        return coreRect;
    }
    
    public static final String[] getPosXAchseDescription() {
    	//Die Reihenfolge der Eintr�ge wird durch die Werte der Konstanten vorgegeben!
    	String result[] = new String[3];
    	result[POS_XACHSE_OBEN] = LT( "Top" );
    	result[POS_XACHSE_UNTEN] = LT( "Bottom" );
    	result[POS_XACHSE_NULLPKT] = LT( "Origin" );
    	return result;
    }

    public static final String[] getPosYAchseDescription() {
    	//Die Reihenfolge der Eintr�ge wird durch die Werte der Konstanten vorgegeben!
    	String result[] = new String[3];
    	result[POS_YACHSE_LINKS] = LT( "Left" );
    	result[POS_YACHSE_RECHTS] = LT( "Right" );
    	result[POS_YACHSE_NULLPKT] = LT( "Origin" );
    	return result;
    }

    public static final String[] getSchriftXAchseDescription() {
    	//Die Reihenfolge der Eintr�ge wird durch die Werte der Konstanten vorgegeben!
    	String result[] = new String[2];
    	result[SCHRIFT_XACHSE_OBEN] = LT( "Top" );
    	result[SCHRIFT_XACHSE_UNTEN] = LT( "Bottom" );
    	return result;
    }

    public static final String[] getSchriftYAchseDescription() {
    	//Die Reihenfolge der Eintr�ge wird durch die Werte der Konstanten vorgegeben!
    	String result[] = new String[2];
    	result[SCHRIFT_YACHSE_LINKS] = LT( "Left" );
    	result[SCHRIFT_YACHSE_RECHTS] = LT( "Right" );
    	return result;
    }

    public final static String LT( String text ) {
        return LocalizedStrings.get( text );
    }
}
