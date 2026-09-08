package de.uniwuerzburg.physik.pakma.gui.widget.graphwidget;

import java.awt.*;
import java.awt.geom.*;
import java.awt.image.*;
import java.util.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.action.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;

/**
 * GraphWidget stellt das Panel f�r den Funktionsplotter
 * dar. Es kann mehrere Skalen (NUMBER_OF_SCALES) und mehrere
 * Kurven (NUMBER_OF_CURVES) besitzen.
 **/

public class GraphWidget extends ImageWidget implements CoordinateSystem {
    private final static boolean DEBUG = false;
    private final static boolean DEBUG_REPAINT = false;
    public final static int NUMBER_OF_CURVES = 12;
    public final static int NUMBER_OF_SCALES = 4;
    public final static String ATTR_POINTARRAY = "ptArray";
    public final static String ATTR_CURVES = "curve";
    public final static String ATTR_SCALES = "scale";
    public final static String NUM_CURVES = "numcurves";
    public final static String NUM_SCALES = "numscales";
    public final static String INFIX = "_";
    public final static String GROUP_BOUNDS = "bounds";
    public final static String GROUP_BASIC = "basic";
    protected GraphCurve[] curves = new GraphCurve[NUMBER_OF_CURVES];
    protected boolean[] curveChanged = new boolean[NUMBER_OF_CURVES];
    protected int numCurves = 0;
    protected GraphScale[] scales = new GraphScale[NUMBER_OF_SCALES];
    protected Image[] scaleImage = new Image[NUMBER_OF_SCALES];
    protected Image backgroundImage = null;
    protected int numScales = 0;
    private Rectangle coreRect = new Rectangle();

    public GraphWidget() {
        super();
    }

    public GraphWidget( WidgetModel model ) {
        super( model );
        //setOpaque( false );
    }

    public Dimension getPreferredSize( int size ) {
        return new Dimension( 200, 200 );
    }

    public Color getPreferredColor() {
        return new Color( 240, 240, 240 );
    }

    public void setup() {
        super.setup();
        if ( model.getName().equals( "GraphWidget10" ) ) {
            ( new GraphCreateScaleCommand( model ) ).execute( null );
            ( new GraphCreateCurveCommand( model, 0 ) ).execute( null );
            model.beginTransaction();
            model.setInt( "scale0_"+GraphScale.ATTR_AUTOMARGIN_ON, 0 );
            model.setDouble( "scale0_"+GraphScale.ATTR_X_MIN, -15 );
            model.setDouble( "scale0_"+GraphScale.ATTR_X_MAX, 15 );
            model.setDouble( "scale0_"+GraphScale.ATTR_Y_MIN, -15 );
            model.setDouble( "scale0_"+GraphScale.ATTR_Y_MAX, 15 );
            model.setInt( "curve0_"+GraphCurve.ATTR_LINES_ON, 0 );
            model.setInt( "curve0_"+GraphCurve.ATTR_POINT_SHAPE, 0 );
            model.setColor( "scale0_"+GraphScale.ATTR_COLOR_AXIS, color );
            model.setColor( "scale0_"+GraphScale.ATTR_COLOR_GRID, color );
            model.setColor( "scale0_"+GraphScale.ATTR_COLOR_TEXT, color );
            model.endTransaction();
            Command cmd;
            for ( int i=-12; i<=12; i++ ) {
                cmd = new GraphAddPointCommand( model, 0,
                                                new Point2D.Double( i*0.6 , -6*Math.cos( i*0.1 ) ) );
                cmd.execute( null );
            }
            for ( int i=-4; i<=4; i++ ) {
                cmd = new GraphAddPointCommand( model, 0,
                                                new Point2D.Double( Math.sin( i*0.7 )+5,
                                                                    10-Math.cos( i*0.7 ) ) );
                cmd.execute( null );
                cmd = new GraphAddPointCommand( model, 0,
                                                new Point2D.Double( Math.sin( i*0.7 )-5,
                                                                    10-Math.cos( i*0.7 ) ) );
                cmd.execute( null );
            }
        }
    }

    public Vector getCoordinateSystems( WidgetModel wm ) {
        int count = wm.getInt( NUM_SCALES );
        Vector v = new Vector();
        if ( count>0 ) {
            for ( int i=0; i<count; i++ )
                v.add( wm.getName()+":Scale"+i );
        }
        return v;
    }

    public ContextMenu getContextMenu() {
        ContextMenu m = super.getContextMenu();
        m.add( LT( "Reset" ), new ClearGraphWidgetAction() );
//        m.add( LT("Manage graphs..."), new DialogGraphManagmentAction( model ) );
        return m;
    }

    public PropertyDialog createPropertyDialog() {
        Model model = getModel();
        PropertyDialog pd = super.createPropertyDialog();
        if ( pd == null )
            pd = new PropertyDialog( model );
        PropertyDialogSheet s = new GraphenPlotterSheet( pd, LT("Graph") );
        pd.addSheet( s, PropertyDialog.FRONT );
        return pd;
    }

    public GraphScale getScale( int scaleID ) {
        if ( scaleID<0 || scaleID>=scales.length )
            return null;
        return scales[scaleID];
    }

    public GraphCurve getCurve( int curveID ) {
        if ( curveID<0 || curveID>=curves.length )
            return null;
        return curves[curveID];
    }

    public void initializeModel( WidgetModel wm, Point pos, Dimension size ) {
        super.initializeModel( wm, pos, size );
        wm.setInt( NUM_SCALES, 0 );
        wm.setInt( NUM_CURVES, 0 );
        wm.assignGroup( WidgetModel.ATTR_X, GROUP_BOUNDS );
        wm.assignGroup( WidgetModel.ATTR_Y, GROUP_BOUNDS );
        wm.assignGroup( WidgetModel.ATTR_WIDTH, GROUP_BOUNDS );
        wm.assignGroup( WidgetModel.ATTR_HEIGHT, GROUP_BOUNDS );
        wm.assignGroup( WidgetModel.ATTR_COLOR, GROUP_BASIC );
        wm.assignGroup( NUM_SCALES, GROUP_BASIC );
        wm.assignGroup( NUM_CURVES, GROUP_BASIC );

        Command cmd = new GraphCreateScaleCommand( wm );
        cmd.execute( null ); 
        cmd = new GraphCreateCurveCommand( wm, 0 );
        cmd.execute( null ); 
    }

    protected void update( Observable o ) {
        if ( DEBUG_REPAINT )
            System.out.println( "update" );
        super.update( o );
        WidgetModel wm = getModel();
        //Im model stehende SKALEN updaten.
        //Dabei nicht existierende Instanzen anlegen
        //und nicht ben�tigte Instanzen l�schen:
        int nums = numScales;
        numScales = wm.getInt( NUM_SCALES );
        if ( numScales>0 ) {
            if ( numScales>scales.length )
                numScales = scales.length;
            for ( int i=0; i<numScales; i++ ) {
                if ( scales[i] == null ) {
                    scaleImage[i] = createBufferImage( getWidth(), getHeight() );
                    scales[i] = new GraphScale( this, i );
                    scales[i].setChanged( true );
                }
                scales[i].setChanged( scales[i].update() );
            }
        }
        for ( int i=numScales; i<nums; i++ ) {
            scales[i] = null;
            scaleImage[i] = null;
        }
        //Im model stehende KURVEN updaten.
        //Dabei nicht existierende Instanzen anlegen
        //und nicht ben�tigte Instanzen l�schen:
        int numc = numCurves;
        numCurves = wm.getInt( NUM_CURVES );
        if ( numCurves>0 ) {
            if ( numCurves>curves.length )
                numCurves = curves.length;
            for ( int i=0; i<numCurves; i++ ) {
                if ( curves[i] == null )
                    curves[i] = new GraphCurve( this, i );
                curveChanged[i] = curves[i].update();
            }
        }
        for ( int i=numCurves; i<numc; i++ ) {
            if ( curves[i]!=null ) {
                curves[i].clear();
                curves[i] = null;
                curveChanged[i] = true;
            }
        }

        // Den Krempel neu zeichnen, sofern erforderlich
        if ( repaintScalesAndCurves() ) {
            if ( DEBUG )
                System.out.println( "update: repaint" );
            repaint();
        }
    }

    private Image createBufferImage( int w, int h ) {
        return new BufferedImage( Math.max( w, 1 ), Math.max( h, 1 ),
                                  BufferedImage.TYPE_INT_ARGB );
    }

    private boolean repaintScalesAndCurves() {
        if ( getModel()==null )
            return false;
        boolean repaint = false;
        Graphics2D g2d;
        int w = (int)getPaintDimension().getX();
        int h = (int)getPaintDimension().getY();
        for ( int i=0; i<scales.length; i++ ) {
            if ( scales[i]==null )
                continue;
            boolean noImg = scaleImage[i]==null;
            if ( scales[i].getChanged() || noImg ) {
                if ( DEBUG )
                    System.out.println( "repaintScalesAndCurves: scale"+i
                                        +(scales[i].getChanged()?" changed":" unchanged")
                                        +(noImg?", no image":"") );
                if ( noImg ) {
                    if ( DEBUG )
                        System.out.println( "createImage["+i+"]: "+w+"x"+h );
                    scaleImage[i] = createBufferImage( w, h );
                }
                try {
                    g2d = (Graphics2D)scaleImage[i].getGraphics();
                    if ( scales[i].getChanged() ) {
                        Composite comp = g2d.getComposite();
                        g2d.setComposite( AlphaComposite.getInstance( AlphaComposite.CLEAR, 0.0f ) );
                        g2d.fillRect( 0, 0, w, h );
                        g2d.setComposite( comp );
                        if ( DEBUG )
                            System.out.println( "repaintScalesAndCurves: scaleImage["+i+"] cleared" );
                    }
                    scales[i].paintGraphScale( g2d );
                    repaint = true;
                } catch ( Exception es ) {
                    System.out.println( "repaintScalesAndCurves: scales redraw exception" );
                }
                if ( noImg )
                    scales[i].setChanged( true ); // Kurve(n) komplett zeichnen
            }
        }
        for ( int i=0; i<curves.length; i++ ) {
            if ( curves[i]!=null ) {
                GraphScale s = curves[i].getScale();
                if ( s==null )
                    continue;
                boolean scaleChanged = s.getChanged();
                if ( curveChanged[i] || scaleChanged ) {
                    if ( DEBUG )
                        System.out.println( "repaintScalesAndCurves: curve"+i
                                            +(curveChanged[i]?" changed":" unchanged")
                                            +", scale "+(scaleChanged?"changed":"unchanged") );
                    if ( scaleChanged ) {
                        if ( DEBUG )
                            System.out.println( "repaintScalesAndCurves: full repaint for curve"+i );
                        curves[i].setFullRedraw();
                    }
                    Image img = scaleImage[s.getID()];
                    try {
                        g2d = (Graphics2D)img.getGraphics();
                        curves[i].paintGraphCurve( g2d );
                        repaint = true;
                    } catch ( Exception ec ) {
                        System.out.println( "repaintScalesAndCurves: scales redraw exception" );
                    }
                }
            }
        }
        for ( int i=0; i<scales.length; i++ ) {
            if ( scales[i]!=null )
                scales[i].setChanged( false );
        }
        return repaint;
    }

    /**
     * Bestimmt ein coreRect unter Beruecksichtigung aller Skalen dieses
     * Diagrams.  Das coreRect der Skala sk, die diese Funktion aufruft, wird
     * verglichen mit den coreRect aller anderen Skalen.
     **/
    public void updateCoreRect( GraphScale sk ) {
        Rectangle actRect = (Rectangle) sk.getCoreRect().clone();
        for ( int i=0; i<scales.length; i++ ) {
            if ( scales[i]!=null && scales[i]!=sk ) {
                actRect = getIntersectRect( actRect, scales[i].getCoreRect() );
            }
            coreRect = actRect;
        }
    }

    /**
     * Generiert aus zwei Rechtecken das Schnittrechteck.
     **/
    public Rectangle getIntersectRect( Rectangle a, Rectangle b ) {
        return (Rectangle)((Rectangle2D)a).createIntersection( (Rectangle2D)b );
    }

    /**
     * setBounds
     **/
    public void setBounds( int x, int y, int w, int h ) {
        int prev_w = getWidth();
        int prev_h = getHeight();
        super.setBounds( x, y, w, h );
        w = (int)getPaintDimension().getX();
        h = (int)getPaintDimension().getY();
        //alle Skalen in der Groesse anpassen:
        for ( int i=0; i<scales.length; i++ ) {
            if ( scales[i]!=null ) {
                int old_w = scales[i].getWidth();
                int old_h = scales[i].getHeight();
                if ( old_w!=w || old_h!=h ) {
                    scales[i].setBounds( 0, 0, w, h );
                    if ( DEBUG )
                        System.out.println( "setBounds: scale"+i+" changed" );
                    scales[i].setChanged( true );
                    scaleImage[i] = null;
                }
            }
        }
        if ( w!=prev_w || h!=prev_h )
            backgroundImage = null;
    }

    /**
     * Gibt das coreRect des Diagrams zurueck.  Dieses coreRect wird aus den
     * coreRect aller Skalen des Diagrams berechnet.
     **/
    public Rectangle getCoreRect() {
        return coreRect;
    }

    public final double getCoreX() {
        return coreRect.getX();
    }

    public final double getCoreY() {
        return coreRect.getY();
    }

    public final double getCoreHeight() {
        return coreRect.getHeight();
    }

    public final double getCoreWidth() {
        return coreRect.getWidth();
    }

    public Graphics2D getGraphicsForScale( int id ) {
        try {
            if ( scaleImage[id]==null )
                return null;
            else
                return (Graphics2D)scaleImage[id].getGraphics();
        } catch ( Exception e ) {
            return null;
        }
    }

    /**
     * L�scht die Punkte aller Graphen des GraphWidgets.
     * Die Instanzen bleiben aber erhalten.
     **/
    public void clear() {
        for ( int i=0; i<curves.length; i++ ) {
            if ( curves[i] != null )
                curves[i].clear();
        }
        for ( int i=0; i<scaleImage.length; i++ ) {
            if ( scaleImage[i]!=null )
                scaleImage[i] = null;
        }
    }

    public static String attrCurveData( int id ) {
        if ( id>=0 ) {
            String s_id = ATTR_CURVES + id + INFIX;
            return WidgetModel.TEMP_PREFIX + s_id + ATTR_POINTARRAY;
        } else
            return null;
    }
    
    public GraphScale[] getScalesArray() {
        return scales;
    }

    public GraphCurve[] getCurvesArray() {
        return curves;
    }

    /**
     * Generiert den PASCL-Befehl <code>addGraphPoint()</code>.
     **/
    protected String getFunctionScript( WidgetModel wm )  {
        if ( wm == null )
            return null;
        String sx;
        String sy;
        String id;
        String name = "<"+wm.getName()+">.";
        String script = new String();
        int num = wm.getInt( NUM_CURVES );
        for ( int i=0; i<num; i++ ) {
            id = ATTR_CURVES + i + INFIX;
            sx = wm.getString( id + GraphenProperties.ATTR_TERM_XFUNC );
            sy = wm.getString( id + GraphenProperties.ATTR_TERM_YFUNC );
            if ( sx==null || sx.equals( "" ) || sy==null || sy.equals( "" ) )
                continue;
            if ( !script.equals( "" ) )
                script += "\n";
            script += name + "addGraphPoint(" + i + ", "
                + sx + ", " + sy + ");";
        }
        return script.equals( "" )?null:script;
    }

    public String getSetupScript( WidgetModel wm ) {
        return "<"+wm.getName()+">.clearGraph();";
    }

    public boolean imageUpdate( Image img, int infoflags,
                                int x, int y, int width, int height ) {
        if ( DEBUG )
            System.out.println( "imageUpdate" );
        return false;
    }

    protected void setImg( Image img ) {
        backgroundImage = null;
        super.setImg( img );
    }

    // wird von paintWidget initialisiert:
    private int paintWidth, paintHeight;
    
    public void paintImage( Graphics g ) {
        if ( backgroundImage==null ) {
            try {
                backgroundImage = createImage( paintWidth, paintHeight );
                Graphics2D g2d = (Graphics2D)backgroundImage.getGraphics();
                super.paintImage( g2d );
                g.drawImage( backgroundImage, 0, 0, this );
            } catch ( Exception e ) {
                super.paintImage( g );
            }
        } else
            g.drawImage( backgroundImage, 0, 0, this );
    }

    public void paintWidget( Graphics g ) {
        Point2D p = getPaintDimension();
        paintWidth = (int)p.getX();
        paintHeight= (int)p.getY();
        g.setColor( color );
        g.fillRect( 0, 0, paintWidth-1, paintHeight-1 );
        super.paintWidget( g );
        if ( DEBUG_REPAINT )
            System.out.print( "paintWidget:" );
        Graphics2D g2d = (Graphics2D)g;
        for ( int i=0; i<scaleImage.length; i++ ) {
            if ( scaleImage[i]!=null ) {
                g2d.drawImage( scaleImage[i], 0, 0, this );
                if ( DEBUG_REPAINT )
                    System.out.print( " "+i );
            }
        }
        if ( DEBUG_REPAINT )
            System.out.println( "" );
        if ( isDesignMode() ) {
            g.setColor( Color.gray );
            g.drawRect( 0, 0, paintWidth-1, paintHeight-1 );
        }
    }
}
