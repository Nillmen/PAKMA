package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.Stroke;
import java.awt.BasicStroke;
import java.awt.Dimension;
import java.awt.Graphics2D;
import java.awt.Point;
import java.awt.Rectangle;
import java.awt.Shape;
import java.awt.geom.Ellipse2D;
import java.awt.geom.GeneralPath;
import java.awt.geom.Point2D;
import java.util.Observable;
import javax.swing.ImageIcon;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;

/* ----------------------------------------------------------------------- *
 *                     A C H T U N G  -  W I C H T I G
 *
 * Der SimpleArrowWidget ist stillgelegt, im FIZ-Sprachgebrauch "frozen" :-)
 * Grund ist folgender: seit der Version 1.27 wird das Attribut "breadth"
 * beruecksichtigt, das frueher zwar in das Model geschrieben wurd (weil
 * der SimpleArrowWidget von ArrowWidget abgeleitet ist), aber keinen
 * Einfluss hatte, d.h. die Pfeile waren alle gleich breit. Da man nun
 * alle aelteren Projekte ueberarbeiten muesste, ist es einfacher den
 * SimpleArrowWidget mit fester Breite einzufrieren und eine neue Klasse
 * anzulegen. Das ist hiermit geschehen, die neue Klasse ist VectorWidget.
 * ----------------------------------------------------------------------- */


/**
 *
 * SimpleArrowWidget (Strichpfeil)
 *
 * SimpleArrowWidget ist von ArrowWidget abgeleitet,
 * besitzt aber eine konstante Breite (DEF_SIMPLE_BREADTH)
 * und nat�rlich einen anderen path (siehe updatePath()).
 *
 * @version $Revision: 1.35 $
 *
 * bearbeitet von M. Suleder
 **/

public class SimpleArrowWidget extends ArrowWidget {
    private final static boolean USE_BREADTH = false;
    public final static String ATTR_DESIGN_SHAFT = "shaftdesign";
    public final static String ATTR_DESIGN_HEAD = "headdesign";
    public final static String ATTR_DESIGN_FOOT = "footdesign";
    public final static String ATTR_LINE_WIDTH = "linewidth";
    public final static String ATTR_LINE_DASHES = "dashes";
    public final static String ATTR_HEAD_POS = "headpos";
    public final static String ATTR_TAIL_POS = "tailpos";
    public final static String ATTR_ALL_DASHED = "alldashed";
    public final static int ARROW_DESIGN_NONE  = 0;
    public final static int ARROW_DESIGN_ANGLE = 1;
    public final static int ARROW_DESIGN_BACKANGLE = 2;
    public final static int ARROW_DESIGN_FLAT = 3;
    public final static int ARROW_DESIGN_RING = 4;
    public final static int ARROW_DESIGN_LHOOK = 5;
    public final static int ARROW_DESIGN_RHOOK = 6;
    public final static int ARROW_DESIGN_HEUER = 7;
    public final static int ARROW_DESIGN_SIMPLE_SHAFT = 0;
    public final static int ARROW_DESIGN_DOUBLE_SHAFT = 1;
    private int foot = ARROW_DESIGN_FLAT;
    private int head = ARROW_DESIGN_ANGLE;
    private int shaft = ARROW_DESIGN_SIMPLE_SHAFT;
    public final static double DEF_BREADTH = 20;
    public final static int DEF_LINE_WIDTH = 3;
    private int lineWidth = -1;
    private String dashString = null;
    private double headpos = 1.0;
    private double tailpos = 0.0;
    private Stroke stroke = null;
    private Stroke fullStroke = null;
    private Shape shaftShape = null;
    private Shape footShape = null;
    private Shape headShape = null;
    private boolean dashedDecorations = false;
         
    /**
     *  Erzeugt ein Element
     **/
    public SimpleArrowWidget( WidgetModel model ) {
	super( model );
        breadth = DEF_BREADTH;
        setLine( DEF_LINE_WIDTH, null );
    }
	
    /**
     *  Erzeugt ein Element
     **/
    public SimpleArrowWidget() {
        super();
        breadth = DEF_BREADTH;
        setLine( DEF_LINE_WIDTH, null );
    }
     
    public void initializeModel( WidgetModel wm, Point pos, Dimension size ) {
    	super.initializeModel( wm, pos, size );
        wm.setInt( ATTR_LINE_WIDTH, DEF_LINE_WIDTH );
    	wm.setInt( ATTR_DESIGN_HEAD, ARROW_DESIGN_ANGLE );
    	wm.setInt( ATTR_DESIGN_FOOT, ARROW_DESIGN_FLAT );
    }
    
    protected void update( Observable o ) {
        int n = model.getInt( ATTR_LINE_WIDTH, DEF_LINE_WIDTH );
        String dash = model.getString( ATTR_LINE_DASHES, null );
        if ( n!=lineWidth || dash!=dashString )
            setLine( n, dash );
        dashedDecorations = model.getBoolean( ATTR_ALL_DASHED, false );
        headpos = model.getDouble( ATTR_HEAD_POS, 1.0 );
        if ( headpos>1.0 || headpos<0.0 )
            headpos = 1.0;
        tailpos = model.getDouble( ATTR_TAIL_POS, 0.0 );
        if ( tailpos>1.0 || tailpos<0.0 )
            tailpos = 0.0;
        head = getHead();
    	foot = getFoot();
        isAntiAliased = (head!=ARROW_DESIGN_HEUER&&foot!=ARROW_DESIGN_HEUER);
        shaft = model.getInt( ATTR_DESIGN_SHAFT, ARROW_DESIGN_SIMPLE_SHAFT );
    	super.update( o );
    }

    public Dimension getPreferredSize( int size ) {
        int n = (int)(breadth + lineWidth);
        return new Dimension( n, 2*n );
    }
    
    public PropertyDialog createPropertyDialog() {
        PropertyDialog dlg = super.createPropertyDialog();
        dlg.addSheet( new DashedVectorSheet( dlg, LT( "Dashes" ) ) );
        return dlg;
    }

    public PropertyDialogSheet getFusspunktSheet( PropertyDialog pd ) {
        return new SimpleArrowSheet( pd, LT( "Vector tail" ) );
    }

    public void paintPath( Graphics2D g2d ) {
    	g2d.setColor( color );
        g2d.setStroke( stroke );
        if ( shaftShape!=null )
            g2d.draw( shaftShape );
        if ( !dashedDecorations )
            g2d.setStroke( fullStroke );
        if ( headShape!=null )
            g2d.draw( headShape );
        if ( footShape!=null )
            g2d.draw( footShape );
    }

    protected void setLine( int width, String dashes ) {
        if ( width<1 )
            width = 1;
        if ( lineWidth!=width || dashes!=dashString || stroke==null ) {
            lineWidth = width;
            dashString = dashes;
            if ( dashString!=null ) {
                stroke = new DashStroke( dashes, width );
                fullStroke = new BasicStroke( width,
                                              BasicStroke.CAP_ROUND,
                                              BasicStroke.JOIN_BEVEL );
            } else {
                stroke = new BasicStroke( width,
                                          BasicStroke.CAP_ROUND,
                                          BasicStroke.JOIN_BEVEL );
                fullStroke = stroke;
            }
        }
    }
    
    /**
     *
     * Ermittelt aus from, to und breadth den path f�r den Pfeil.
     *
     * mx,my - Vektor in Richtung der Feder (L�nge 1)
     * b  - L�nge unnormierter Federvektor
     * nx,ny - Normalenvektor der Feder (L�nge 1)
     *
     **/
    public Rectangle updatePath( Point2D from, Point2D to ) {
    	double x2 = from.getX();
    	double y2 = from.getY();
    	double x1 = to.getX();
    	double y1 = to.getY();
    	double mx = ( x2 - x1 );
    	double my = ( y2 - y1 );
    	double b = ( Math.sqrt( (mx) * (mx) + (my) * (my) ) );
    	mx = mx / b;
    	my = my / b;
    	double nx =  my;
    	double ny = -mx;
    	double l = 2 * breadth / 3;	//L�nge der Pfeilspitze
    	if ( 2*l>=b )
            l = b/2;

        path.reset();

        //Schaft:
        double _x1, _x2, _y1, _y2;
        if ( shaft==ARROW_DESIGN_SIMPLE_SHAFT ) {
            switch ( head ) {
                case ARROW_DESIGN_RING:
                    _x1 = x1 + mx*lineWidth*2.6;
                    _y1 = y1 + my*lineWidth*2.6;
                    break;
                default:
                    _x1 = x1; _y1 = y1;
            }
            switch ( foot ) {
                case ARROW_DESIGN_RING:
                    _x2 = x2 - mx*lineWidth*2.6;
                    _y2 = y2 - my*lineWidth*2.6;
                    break;
                default:
                    _x2 = x2; _y2 = y2;
            }
            path.moveTo( (float)_x1, (float)_y1 );
            path.lineTo( (float)_x2, (float)_y2 );
        } else {
            double dx = nx*lineWidth;
            double dy = ny*lineWidth;
            switch ( head ) {
                case ARROW_DESIGN_ANGLE:
                    _x1 = x1 + mx*lineWidth*1.2;
                    _y1 = y1 + my*lineWidth*1.2;
                    break;
                case ARROW_DESIGN_BACKANGLE:
                    _x1 = x1 - mx*lineWidth;
                    _y1 = y1 - my*lineWidth;
                    break;
                case ARROW_DESIGN_RING:
                    _x1 = x1 + mx*lineWidth*2.4;
                    _y1 = y1 + my*lineWidth*2.4;
                    break;
                default:
                    _x1 = x1; _y1 = y1;
            }
            switch ( foot ) {
                case ARROW_DESIGN_ANGLE:
                    _x2 = x2 - mx*lineWidth*1.2;
                    _y2 = y2 - my*lineWidth*1.2;
                    break;
                case ARROW_DESIGN_BACKANGLE:
                    _x2 = x2 + mx*lineWidth;
                    _y2 = y2 + my*lineWidth;
                    break;
                case ARROW_DESIGN_RING:
                    _x2 = x2 - mx*lineWidth*2.4;
                    _y2 = y2 - my*lineWidth*2.4;
                    break;
                default:
                    _x2 = x2; _y2 = y2;
            }
            path.moveTo( (float)(_x1-dx), (float)(_y1-dy) );
            path.lineTo( (float)(_x2-dx), (float)(_y2-dy) );
            path.moveTo( (float)(_x1+dx), (float)(_y1+dy) );
            path.lineTo( (float)(_x2+dx), (float)(_y2+dy) );
        }
        shaftShape = new GeneralPath( path );
        
    	//Fuss und Kopf:
        DesignShape fs = null;
        DesignShape hs = null;
        switch ( foot ) {
            case ARROW_DESIGN_ANGLE: fs = new AngleShape(); break;
            case ARROW_DESIGN_BACKANGLE: fs = new BackangleShape(); break;
            case ARROW_DESIGN_FLAT: fs = new FlatShape(); break;
            case ARROW_DESIGN_RING: fs = new RingShape(); break;
            case ARROW_DESIGN_LHOOK:
            case ARROW_DESIGN_RHOOK: fs = new HookShape( foot ); break;
            case ARROW_DESIGN_HEUER: fs = new HeuerShape(); break;
        }
        switch ( head ) {
            case ARROW_DESIGN_ANGLE: hs = new AngleShape(); break;
            case ARROW_DESIGN_BACKANGLE: hs = new BackangleShape(); break;
            case ARROW_DESIGN_FLAT: hs = new FlatShape(); break;
            case ARROW_DESIGN_RING: hs = new RingShape(); break;
            case ARROW_DESIGN_LHOOK:
            case ARROW_DESIGN_RHOOK: hs = new HookShape( head ); break;
            case ARROW_DESIGN_HEUER: hs = new HeuerShape(); break;
        }
        if ( fs != null ) {
            double tx = x2-(x2-x1)*tailpos;
            double ty = y2-(y2-y1)*tailpos;
            fs.setDirection( mx, my );
            fs.setNormalDirection( nx, ny );
            fs.setPosition( tx, ty );
            fs.setLength( l );
            fs.setWhichEnd( -1 );
            footShape = fs.getShape();
            path.append( footShape, false );
        } else
            footShape = null;
        if ( hs != null ) {
            double hx = x2-(x2-x1)*headpos;
            double hy = y2-(y2-y1)*headpos;
            hs.setDirection( mx, my );
            hs.setNormalDirection( nx, ny );
            hs.setPosition( hx, hy );
            hs.setLength( l );
            hs.setWhichEnd( 1 );
            headShape = hs.getShape();
            path.append( headShape, false );
        } else
            headShape = null;

        // gesamte Ausdehnung bestimmen:
    	Shape shape = fullStroke.createStrokedShape( path );
    	return shape.getBounds();
    }
    
    /**
     * Liest das Design der Pfeilspitze aus dem model
     **/
    public int getHead() {
        return model.getInt( ATTR_DESIGN_HEAD );
    }
    
    /**
     * Liest das Design des Pfeilfusses aus dem model
     **/
    public int getFoot() {
        return model.getInt( ATTR_DESIGN_FOOT );
    }

    /**
     * Liniendesign
     **/
    public void setArrowStroke(BasicStroke stroke) {
        this.stroke = stroke;
    }

    /**
     * Liniendesign
     **/
    public Stroke getArrowStroke() {
        return stroke;
    }

    public double getBreadth() {
        if ( USE_BREADTH )
            return model.getDouble( ATTR_BREADTH, DEF_BREADTH );
        else
            return DEF_BREADTH;
    }
    
    /**
     * Gibt die Designs als ImageIcon[] zur�ck
     **/
    public static ImageIcon[] getImageIconList() {
    	String[] designs = { LT("None"), LT("Arrowhead"), LT("Arrowtail"),
                             LT("Flat"), LT("Ring"), LT("Left hook"),
                             LT("Right hook"), LT("Heuer") };
    	String[] files = { "arrowdesignnone.gif", "arrowdesignangle.gif",
                           "arrowdesignbackangle.gif", "arrowdesignflat.gif",
                           "arrowdesignring.gif", "arrowdesignlhook.gif",
                           "arrowdesignrhook.gif", "arrowdesignangle.gif" };
    	ResourceIcon[] images = new ResourceIcon[designs.length];
    	for ( int i=0; i<designs.length; i++ ) {
    		images[i] = new ResourceIcon( "images/" + files[i] );
    		images[i].setDescription( designs[i] );
        }
    	return images;
    }

    //**inner classes:***************************************************
    
    private abstract class DesignShape {
    	protected double mx;
    	protected double my;
    	protected double nx;
    	protected double ny;
    	protected int i;
    	protected double l;
    	protected double x;
    	protected double y;
    
    	protected void setDirection( double mx, double my ) {
    		this.mx = mx;
    		this.my = my;
        }
    	
    	protected void setNormalDirection( double nx, double ny ) {
    		this.nx = nx;
    		this.ny = ny;
        }
    	
    	protected void setWhichEnd( int i ) {
    		if ( i < 0 )
                    this.i = -1;
    		else
                    this.i = 1;
        }
    	
    	protected void setLength( double l ) {
    		this.l = l;
        }
        
    	protected void setPosition( double x, double y ) {
    		this.x = x;
    		this.y = y;
        }
    	
    	abstract protected Shape getShape();
    }

    private class AngleShape extends DesignShape {
    	protected Shape getShape() {
    		GeneralPath path = new GeneralPath();
    		path.moveTo( (float) (x),
                             (float) (y) );
                path.lineTo( (float) (x + i*l*mx - nx*breadth/2),
                             (float) (y + i*l*my - ny*breadth/2) );
                path.moveTo( (float) (x),
                             (float) (y) );
                path.lineTo( (float) (x + i*l*mx + nx*breadth/2),
                             (float) (y + i*l*my + ny*breadth/2) );
                return path;
        }
    }

    private class HookShape extends DesignShape {
        private int design;

        public HookShape( int design ) {
            this.design = design;
        }

        protected Shape getShape() {
            GeneralPath path = new GeneralPath();
            if ( design==ARROW_DESIGN_LHOOK ) {
                path.moveTo( (float) (x),
                             (float) (y) );
                path.lineTo( (float) (x + i*l*mx - nx*breadth/2),
                             (float) (y + i*l*my - ny*breadth/2) );
            } else {
                path.moveTo( (float) (x),
                             (float) (y) );
                path.lineTo( (float) (x + i*l*mx + nx*breadth/2),
                             (float) (y + i*l*my + ny*breadth/2) );
            }
            return path;
        }
    }
    
    private class FlatShape extends DesignShape {
    	protected Shape getShape() {
    		GeneralPath path = new GeneralPath();
    		double footBreadth = breadth - 2.0;
                path.moveTo( (float) (x - nx*footBreadth/2),
                             (float) (y - ny*footBreadth/2) );
                path.lineTo( (float) (x + nx*footBreadth/2),
                             (float) (y + ny*footBreadth/2) );
    		return path;
        }
    }

    private class RingShape extends DesignShape {
        protected Shape getShape() {
            double size = lineWidth*5;
            return new Ellipse2D.Double( x-size/2, y-size/2, size, size );
        }
    }
    
    private class BackangleShape extends AngleShape {
    	protected Shape getShape() {
    		i = -i;
    		return super.getShape();
        }
    }

    private class HeuerShape extends DesignShape {
        protected Shape getShape() {
            GeneralPath path = new GeneralPath();
            double size = breadth/2;
            path.moveTo( (float) (x),
                         (float) (y) );
            path.lineTo( (float) (x + size*(i*mx - nx)),
                         (float) (y + size*(i*my - ny)) );
            path.moveTo( (float) (x),
                         (float) (y) );
            path.lineTo( (float) (x + size*(i*mx + nx)),
                         (float) (y + size*(i*my + ny)) );
            return path;
        }
    }
}
