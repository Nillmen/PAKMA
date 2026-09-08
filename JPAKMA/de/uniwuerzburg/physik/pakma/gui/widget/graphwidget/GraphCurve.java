package de.uniwuerzburg.physik.pakma.gui.widget.graphwidget;

import java.util.*;
import java.awt.*;
import java.awt.geom.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.widget.CoordinateWidget;


/**
 * GraphCurve
 *
 * GraphCurve repr�sentiert eine Kurve in einem Graphen.
 *
 * Komplett �berarbeitet.
 **/

public class GraphCurve {
    private final static boolean DEBUG = false;
    private final static boolean DEBUG_REDRAW = false;
    public final static String ATTR_NAME = "aname";
    public final static String ATTR_ATTACHED_SCALE = "attachedscale";
    public final static String ATTR_LINES_ON = "lineson";
    public final static String ATTR_LINES_COLOR = "linescolor";
    public final static String ATTR_LINES_WIDTH = "lineswidth";
    public final static String ATTR_POINT_COLOR = "pointcolor";
    public final static String ATTR_POINT_SHAPE = "pointshape";
    public final static String ATTR_POINT_SIZE = "pointsize";
    public final static String ATTR_LINE_DASHES = "dashes";

    private GraphWidget graph = null;
    private GraphScale scale = null;
    private Vector data = null;
    private int count = -1;
    private boolean drawLines = true;
    private int firstDotToRedraw = 0;
    private CurvePainter curvePainter;
    private int prevDotSize = -1;
    private double prevLineWidth = (double)CurvePainter.DEFAULT_LINE_WIDTH;

    private double xMin, xMax, yMin, yMax;
    private boolean resetRange;

    private int id = 0;
    private String attrScale;
    private String attrDrawLines;
    private String attrLineColor;
    private String attrLineWidth;
    private String attrDotColor;
    private String attrDotShape;
    private String attrDotSize;
    private String attrLineDashes;
    private String attrData;

    // nur solange n�tig, bis gekl�rt ist, warum die y-Achse gespiegelt ist
    private Point2D tmpPoint = new Point2D.Double();
    private final static boolean Y_FIX = true;

    public GraphCurve( GraphWidget graph, int id ) {
        curvePainter = new CurvePainter( CurvePainter.SHAPE_CIRCLE_FILLED,
                                         Color.red, Color.darkGray );
        setGraphWidget( graph );
        setID( id );
        clear();
    }

    /**
     * Macht die Kurve mit ihrem Diagramm bekannt.
     **/
    public void setGraphWidget( GraphWidget graph ) {
        this.graph = graph;
    }

    /**
     * Macht die Kurve mit ihrer Skala bekannt.
     **/
    public void setScale( GraphScale s ) {
        scale = s;
    }

    /**
     * Gibt die Skala der Kurve zur�ck.
     **/
    public GraphScale getScale() {
        return scale;
    }

    protected void setID( int id ) {
        this.id = id;
        String idStr = GraphWidget.ATTR_CURVES + id + GraphWidget.INFIX;
    	attrScale = idStr+ATTR_ATTACHED_SCALE;
    	attrDrawLines = idStr+ATTR_LINES_ON;
    	attrLineColor = idStr+ATTR_LINES_COLOR;
    	attrLineWidth = idStr+ATTR_LINES_WIDTH;
    	attrDotColor = idStr+ATTR_POINT_COLOR;
        attrDotShape = idStr+ATTR_POINT_SHAPE;
        attrDotSize = idStr+ATTR_POINT_SIZE;
        attrLineDashes = idStr+ATTR_LINE_DASHES;
        attrData = WidgetModel.TEMP_PREFIX + idStr + GraphWidget.ATTR_POINTARRAY;
    }

    protected int getID() {
        return id;
    }

    /**
     * legt die Farbe der gezeichneten Punkte fest
     **/
    public void setDotColor( Color c ) {
        curvePainter.setDotColor( c );
    }

    /**
     * gibt die Farbe der gezeichneten Punkte zurueck
     **/
    public Color getDotColor() {
        return curvePainter.getDotColor();
    }

    /**
     * legt die Farbe der Verbindungslinien fest
     **/
    public void setLineColor( Color c ) {
        curvePainter.setLineColor( c );
    }

    /**
     * gibt die Farbe der Verbindungslinien zurueck
     **/
    public Color getLineColor() {
        return curvePainter.getLineColor();
    }

    /**
     * legt die Strichelung der Verbindungslinien fest
     **/
    public boolean setLineDashes( String dashes ) {
        return curvePainter.setLineDashes( dashes );
    }
    
    /**
     * gibt die Strichelung der Verbindungslinien zurueck
     **/
    public String getLineDashes() {
        return curvePainter.getLineDashes();
    }

    /**
     * legt die Form der gezeichneten Punkte fest
     **/
    public void setDotShape( int shape ) {
        curvePainter.setShape( shape );
    }

    /**
     * gibt die Form der gezeichneten Punkte zurueck
     **/
    public int getDotShape() {
        return curvePainter.getShape();
    }

    /**
     * Schaltet die Verbindungslinie zwischen den Messpunkten ein oder aus.
     **/
    public void setDrawLines( boolean b ) {
        drawLines = b;
    }
    
    /**
     * Gibt zurueck, ob die Verbindungslinie zwischen den Messpunkten ein oder
     * ausgeschaltet ist.
     **/
    public boolean getDrawLines() {
        return drawLines;
    }

    /**
     * L�scht alle Punkte des Graphen
     **/
    public void clear() {
        data = null;
        if ( scale!=null )
            scale.clear();
        firstDotToRedraw = 0;
        count = 0;
        xMin = xMax = yMin = yMax = 0.0;
        resetRange = true;
    }
    
    public void setFullRedraw() {
        firstDotToRedraw = 0;
    }

    public boolean isEmpty() {
        return data==null || data.size()==0;
    }

    /**
     * Weist der Kurve die Daten aus den Model-Eintr�gen zu
     **/
    protected boolean update() {
        if ( graph==null )
            return false;
        boolean changed = false;
        boolean scaleChanged = false;
        boolean dataChanged = false;
    	WidgetModel model = graph.getModel();
    	// Skala:
    	int scaleID = model.getInt( attrScale );
        GraphScale aScale = graph.getScale( scaleID );
        if ( aScale!=scale ) {
            if ( DEBUG )
                System.out.println( "update: scale changed" );
            changed = true;
            setScale( aScale );
        }
    	// Aussehen:
        boolean old_b = drawLines;
    	drawLines = model.getBoolean( attrDrawLines );
        if ( old_b!=drawLines ) {
            if ( DEBUG )
                System.out.println( "update: drawLines changed" );
            changed = true;
        }
        Color c = model.getColor( attrLineColor, Color.darkGray );
        if ( curvePainter.getLineColor()!=c ) {
            curvePainter.setLineColor( c );
            if ( DEBUG )
                System.out.println( "update: line color changed" );
            changed = true;
        }
        c = model.getColor( attrDotColor, Color.red );
        if ( curvePainter.getDotColor()!=c ) {
            curvePainter.setDotColor( c );
            if ( DEBUG )
                System.out.println( "update: dot color changed" );
            changed = true;
        }
        int sh = model.getInt( attrDotShape );
        if ( curvePainter.getShape()!=sh ) {
            curvePainter.setShape( sh );
            if ( DEBUG )
                System.out.println( "update: dot shape changed" );
            changed = true;
        }
        int n = model.getInt( attrDotSize, -1 );
        if ( prevDotSize!=n ) {
            curvePainter.setDotSize( n );
            if ( DEBUG )
                System.out.println( "update: dot size changed" );
            prevDotSize = n;
            changed = true;
        }
        double d = model.getDouble( attrLineWidth, 1.0 );
        if ( prevLineWidth!=d ) {
            curvePainter.setLineWidth( (float)d );
            if ( DEBUG )
                System.out.println( "update: line width changed" );
            prevLineWidth = d;
            changed = true;
        }
        if ( setLineDashes( model.getString( attrLineDashes, null ) ) ) {
            if ( DEBUG )
                System.out.println( "update: line dashes changed" );
            changed = true;
        }
    	// Me�punkte:
        Object obj = model.get( attrData );
        if ( obj!=data ) {
            changed = dataChanged = true;
            count = 0;
            if ( scale!=null )
                scale.clear();
            if ( DEBUG )
                System.out.println( "update: data container changed" );
        }
        if ( obj==null ) {
            if ( data!=null ) {
                clear();
                scaleChanged = true;
                changed = true;
                if ( DEBUG )
                    System.out.println( "update: data now available" );
            }
        } else {
            try {
                data = (Vector)obj;
            } catch ( Exception e ) {
                data = null;
                count = 0;
            }
        }
        if ( data!=null ) {
            int idx;
            int newCount = data.size();
            dataChanged = newCount!=count;
            if ( newCount<count ) {
                if ( scale!=null )
                    scale.clear();
                idx = firstDotToRedraw = 0;
            } else {
                idx = count;
            }
            count = newCount;
            try {
                while ( idx<count ) {
                    scaleChanged |= addPoint( (Point2D)data.elementAt( idx++ ) );
                }
            } catch ( Exception e ) {
            }
        }
        if ( scaleChanged ) {
            // Skalierung hat sich geaendert...
            firstDotToRedraw = 0;
            NotificationCenter.sharedCenter().publish( model,
                                                       CoordinateWidget.MSG_COORD_SYSTEM_UPDATE,
                                                       null );
        }
        if ( changed ) {
            // diverse andere Attribute haben sich geaendert...
            firstDotToRedraw = 0;
            // Komplettes L�schen & Neuzeichnen erzwingen (pfui)
            if ( scale!=null )
                scale.setChanged( true );                
        }
        if ( DEBUG )
            System.out.println( "update: changed="+changed
                                +", scaleChanged="+scaleChanged
                                +", dataChanged="+dataChanged );
        if ( DEBUG_REDRAW )
            System.out.println( "update: "+firstDotToRedraw );
        return changed || scaleChanged || dataChanged;
    }

    /**
     * F�gt das aktuelle Wertepaar der Skala hinzu.
     **/
    protected boolean addPoint( Point2D pt ) {
        if ( pt==null || scale==null )
            return false;
        if ( Y_FIX ) {
            tmpPoint.setLocation( pt.getX(), -pt.getY() );
            return scale.updateKOS( tmpPoint );
        }
        if ( resetRange ) {
            xMin = xMax = pt.getX();
            yMin = yMax = pt.getY();
        } else {
            double x = pt.getX(), y = pt.getY();
            if ( x<xMin )
                xMin = x;
            else if ( x>xMax )
                xMax = x;
            if ( y<yMin )
                yMin = y;
            else if ( y>yMax )
                yMax = y;
        }
        return scale.updateKOS( pt );
    }

    public double getMinX() {
        return xMin;
    }

    public double getMaxX() {
        return xMax;
    }

    public double getMinY() {
        return yMin;
    }

    public double getMaxY() {
        return yMax;
    }

    public void paintGraphCurve( Graphics2D g2d ) {
        if ( DEBUG_REDRAW )
            System.out.println( "paintGraphCurve: "+firstDotToRedraw );
        // Es gibt einen Effekt, an dem ich mir bislang die Z�hne ausgebissen
        // habe: wenn durch die Autoskalierung die Skala ge�ndert wird, dann
        // flackert erstens die Anzeige, obwohl das nicht sein d�rfte, da
        // zwischen dem L�schen des Images und dem Neuzeichnen von Skala und
        // Kurve kein Redraw des Widget stattfindet (oder?) und au�erdem - das
        // ist der Effekt auf den ich hier hinaus m�chte - fehlen manchmal
        // Punkte in der Kurve, bzw. manchmal auch gr��ere Strecken der Kurve.
        // Diese werden definitiv nicht in das Image hineingezeichnet und sind
        // kein Effekt des Neuzeichnen des Images.
        //
        // Eine Erkl�rung w�re gewesen, da� vor dem Abschlu� des drawCurve hier
        // durch den Skript-Thread die update-Methode bereits (mehrfach)
        // aufgerufen wurde und dort firstDotToRedraw auf Null gesetzt wurde,
        // hier aber am Ende dann auf count-1, wobei count auch schon einen
        // anderen Wert h�tte als bei Eintritt in paintGraphCurve.
        //
        // Zum Test wird daher count und firstDotToRedraw bei Eintritt erst
        // einmal gesichert und firstDotToRedraw nur dann ge�ndert, wenn es
        // noch unver�ndert ist.
        //
        // Der Effekt tritt aber weiterhin auf... Keine L�sung in Sicht *sigh*
        int dotCount = count;
        int firstDot = firstDotToRedraw;
        if ( data==null || dotCount<=0 )
            return;
        curvePainter.drawCurve( g2d, data, scale, firstDotToRedraw, dotCount-1, drawLines );
        if ( firstDot==firstDotToRedraw )
            firstDotToRedraw = dotCount-1;
    }
}
