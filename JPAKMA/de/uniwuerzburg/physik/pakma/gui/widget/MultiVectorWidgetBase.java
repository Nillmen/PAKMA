//
//  MultiVectorWidgetBase.java
//  jpakma
//
//  Created by Stefan Schoenberger on Wed Apr 23 2003.
//  Copyright (c) 2003 Uni Wuerzburg. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.gui.widget;


import java.awt.BasicStroke;
import java.awt.Color;
import java.awt.Dimension;
import java.awt.Graphics;
import java.awt.Graphics2D;
import java.awt.Point;
import java.awt.RenderingHints;
import java.awt.Shape;
import java.awt.Stroke;
import java.awt.geom.AffineTransform;
import java.awt.geom.Ellipse2D;
import java.awt.geom.GeneralPath;
import java.awt.geom.Line2D;
import java.awt.geom.Point2D;
import java.awt.geom.Rectangle2D;
import java.util.Iterator;
import java.util.Observable;
import java.util.Vector;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;


/**
 *
 * MultiVectorWidgetBase
 *
 * Basisklasse für Vektorkamm und Vektorkette
 *
 * @version $Revision: 1.24 $
 **/

public class MultiVectorWidgetBase extends AnimWidgetBase {
    protected final static boolean DEBUG = false;
    protected final static CompoundShape NULL_SHAPE = new CompoundShape();
    public final static String ATTR_REL_ANGLES = "relativeAngles";
    public final static String ATTR_RELATIVE = "relative";
    public final static String ATTR_COUNT = "count";
    public final static String ATTR_WEIGHT = "weight";
    public final static String ATTR_STYLE = "style";
    public final static String PREFIX_LENGTH = "length";
    public final static String PREFIX_ANGLE = "angle";
    public final static String ATTR_POS_X = "posx";
    public final static String ATTR_POS_Y = "posy";
    public final static String PREFIX_COLOR = "color";
    public final static String PREFIX_RELATIVE = "relative";

    public final static int STYLE_PLAIN = 0;
    public final static int STYLE_ARROW = 1;
    public final static int STYLE_BALL = 2;

    protected final ColorShapePainter painter = new ColorShapePainter();
    
    protected boolean isAntiAliased = true;
    protected int weight = 1;
    protected int style = STYLE_ARROW;
    protected CompoundShape shape = null;
    protected CompoundShape designshape = null;

    public MultiVectorWidgetBase( WidgetModel model ) {
        super( model );
    }

    public MultiVectorWidgetBase() {
        super();
    }

    public WidgetModifier getMoveModifier() {
        return null;
    }

    public WidgetModifier getResizeModifier() {
        return null;
    }

    public WidgetModifier getRotateModifier() {
        return null;
    }

    public PropertyDialog createPropertyDialog() {
        return null;
    }

    public void setDesignMode( boolean design ) {
        boolean changed = isDesignMode()!=design;
        super.setDesignMode( design );
        if ( changed )
            update( model );
    }

    public void initializeModel( WidgetModel wm, Point pos, Dimension size ) {
        Color color = getPreferredColor();
        wm.setColor( WidgetModel.ATTR_COLOR, color==null?Color.blue:color );
        wm.setInt( WidgetModel.ATTR_ZORDER, 0 );
        wm.setInt( ATTR_WEIGHT, 1 );
    }

    protected void update( Observable o ) {
        super.update( o );
        setStyle( model.getInt( ATTR_STYLE, STYLE_ARROW ) );
        setWeight( model.getInt( ATTR_WEIGHT ) );
        CompoundShape s = updateShape();
        setShape( s );
        Rectangle2D r2d = s.getBounds2D();
        if ( isDesignMode() ) {
            designshape = updateDesignShape();
            if ( designshape!=null )
                r2d.add( designshape.getBounds2D() );
        } else
            designshape = null;
        setBounds( (int)r2d.getX()-weight, (int)r2d.getY()-weight,
                   (int)r2d.getWidth()+2*weight+1, (int)r2d.getHeight()+2*weight+1 );
    }

    protected void updateBounds( Observable o ) {
        // bounds wird schon innerhalb update() gesetzt...
    }
    
    protected CompoundShape getShape() {
        return shape;
    }

    protected void setShape( CompoundShape shape ) {
        this.shape = shape;
    }

    protected void setWeight( int w ) {
        if ( w>=1 )
            weight = w;
    }

    protected void setStyle( int s ) {
        style = s;
    }

    protected VectorShape createShape( int style, int weight ) {
        switch ( style ) {
            case STYLE_PLAIN:
                return new LineVectorShape( weight );
            case STYLE_BALL:
                return new BallVectorShape( weight );
        }
        return new SimpleVectorShape( weight );
    }
    
    protected Color getShapeColor( int i ) {
        return color;
    }
    
    protected CompoundShape updateShape() {
        return NULL_SHAPE;
    }

    protected CompoundShape updateDesignShape() {
        return null;
    }
    
    public boolean contains( int x, int y ) {
        if ( isLocked() )
            return false;
        if ( shape==null )
            return getBounds().contains( x+getX(), y+getY() );
        else {
            double px = x+getX()-3;
            double py = y+getY()-3;
            for ( int i=0; i<shape.size(); i++ ) {
                Shape s = shape.get( i );
                if ( s!=null && s.intersects( px, py, 6, 6 ) )
                    return true;
            }
        }
        return false;
    }

    public void paint( Graphics g ) {
        g.setColor( color );
        Graphics2D g2d = (Graphics2D)g;
        if ( isAntiAliased ) {
            g2d.setRenderingHint( RenderingHints.KEY_ANTIALIASING,
                                  RenderingHints.VALUE_ANTIALIAS_ON );
        }
        if ( DEBUG )
            g2d.drawRect( 0, 0, (int)getWidth()-1, (int)getHeight()-1 );
        if ( shape!=null ) {
            g2d.transform( AffineTransform.getTranslateInstance( -getX(), -getY() ) );
            paintShape( g2d, shape );
        }
    }

    protected void paintShape( Graphics2D g2d, CompoundShape shape ) {
        shape.paint( g2d, painter );
        if ( designshape!=null ) {
            g2d.setColor( Color.red );
            designshape.paint( g2d );
        }
    }

    protected void paintBackground( Graphics g ) {
    }

    protected String addLine( String str, String s ) {
        if ( str!=null )
            return str+"\n"+s;
        else
            return s;
    }

    protected String getAttributeOrScript( WidgetModel wm, String attr, String def ) {
        String s = wm.getString( attr+PropertyDialogSheet.SCRIPT_SUFFIX, null );
        if ( s!=null )
             return s;
        return  wm.getString( attr, def );
    }

    protected boolean hasScript( WidgetModel wm, String attr ) {
        return wm.contains( attr+PropertyDialogSheet.SCRIPT_SUFFIX );
    }
    
    protected String getBoundsScript( WidgetModel wm ) {
        if ( wm == null )
            return null;
        String w = "<"+wm.getName()+">";
        String s = null;
        int count = wm.getInt( ATTR_COUNT );
        for ( int i=0; i<count; i++ ) {
            String l = wm.getString( PREFIX_LENGTH+i+PropertyDialogSheet.SCRIPT_SUFFIX, null );
            String a = wm.getString( PREFIX_ANGLE+i+PropertyDialogSheet.SCRIPT_SUFFIX, null );
            if ( l!=null || a!=null ) {
                if ( l!=null )
                    s = addLine( s, w+".setAttr( \""+PREFIX_LENGTH+i+"\", "+l.trim()+" );" );
                if ( a!=null )
                    s = addLine( s, w+".setAttr( \""+PREFIX_ANGLE+i+"\", "+a.trim()+" );" );
            } else {
                String x = wm.getString( ATTR_POS_X+i+PropertyDialogSheet.SCRIPT_SUFFIX, null );
                String y = wm.getString( ATTR_POS_X+i+PropertyDialogSheet.SCRIPT_SUFFIX, null );
                if ( x!=null )
                    s = addLine( s, w+".setAttr( \""+ATTR_POS_X+i+"\", "+x.trim()+" );" );
                if ( y!=null )
                    s = addLine( s, w+".setAttr( \""+ATTR_POS_Y+i+"\", "+y.trim()+" );" );
            }
        }
        if ( hasScript( wm, "colorr" ) || hasScript( wm, "colorg" )
             || hasScript( wm, "colorb" ) || hasScript( wm, "colora" ) ) {
            Color c = wm.getColor( WidgetModel.ATTR_COLOR );
            String cr = getAttributeOrScript( wm, "colorr", String.valueOf( c.getRed() ) ).trim();
            String cg = getAttributeOrScript( wm, "colorg", String.valueOf( c.getGreen() ) ).trim();
            String cb = getAttributeOrScript( wm, "colorb", String.valueOf( c.getBlue() ) ).trim();
            String ca = getAttributeOrScript( wm, "colora", String.valueOf( c.getAlpha() ) ).trim();
            s = addLine( s, w+".setColor( "+cr+", "+cg+", "+cb+", "+ca
                         +", \""+PREFIX_COLOR+"\" );" );
        }
        return s;
    }
    
    protected class ColorShapePainter implements CompoundShape.ShapePainter {
        public void paint( Graphics2D g2d, int i, Shape s ) {
            g2d.setColor( getShapeColor( i ) );
            g2d.fill( s );
        }
    }
}

// ---------------------------------------------------------------------

class CompoundShape {
    private final static Rectangle2D NULL_BOUNDS = new Rectangle2D.Double();
    private final static DefaultShapePainter dsp = new DefaultShapePainter();
    private Vector shapes = new Vector();
    private Rectangle2D bounds = null;

    public void add( Shape shape ) {
        shapes.add( shape );
        if ( shape!=null ) {
            if ( bounds==null ) {
                Rectangle2D r = shape.getBounds2D();
                bounds = new Rectangle2D.Double( r.getX(), r.getY(),
                                                 r.getWidth(), r.getHeight() );
            } else
                bounds.add( shape.getBounds2D() );
        }
    }

    public boolean contains( double x, double y ) {
        // return bounds.contains( x, y );
        Iterator i = shapes.iterator();
        while ( i.hasNext() ) {
            Shape s = (Shape)i.next();
            if ( s.contains( x, y ) )
                 return true;
        }
        return false;
    }

    public boolean contains( Point2D p ) {
        return contains( p.getX(), p.getY() );
    }

    public Rectangle2D getBounds2D() {
        if ( bounds==null )
            return NULL_BOUNDS;
        return new Rectangle2D.Double( bounds.getX(), bounds.getY(),
                                       bounds.getWidth(), bounds.getHeight() );
    }

    public Iterator iterator() {
        return shapes.iterator();
    }

    public int size() {
        return shapes.size();
    }

    public Shape get( int i ) {
        try {
            return (Shape)shapes.get( i );
        } catch ( Exception e ) {
            return null;
        }
    }

    public void paint( Graphics2D g2d ) {
        paint( g2d, dsp );
    }

    public void paint( Graphics2D g2d, ShapePainter painter ) {
        try {
            for ( int i=0; i<shapes.size(); i++ ) {
                Shape s = (Shape)shapes.get( i );
                if ( s!=null )
                    painter.paint( g2d, i, s );
            }
        } catch ( Exception e ) {
            System.out.println( "CompoundShape.paint Exception" );
        }
    }

    public interface ShapePainter {
        public void paint( Graphics2D g2d, int i, Shape s );
    }

    private static class DefaultShapePainter implements ShapePainter {
        public void paint( Graphics2D g2d, int i, Shape s ) {
            g2d.fill( s );            
        }
    }
}

class VectorShape {
    protected Stroke stroke = null;

    public VectorShape() {
        this( 1 );
    }

    public VectorShape( int weight ) {
        stroke = new BasicStroke( weight,
                                  BasicStroke.CAP_ROUND,
                                  BasicStroke.JOIN_BEVEL );
    }

    public Shape generateShape( double x1, double y1, double x2, double y2 ) {
        return null;
    }

    public Shape generateShape() {
        return null;
    }
}

class LineVectorShape extends VectorShape {

    public LineVectorShape() {
        this( 1 );
    }

    public LineVectorShape( int weight ) {
        super( weight );
    }

    public Shape generateShape( double x1, double y1, double x2, double y2 ) {
        return stroke.createStrokedShape( new Line2D.Double( x1, y1, x2, y2 ) );
    }
}

class PolylineVectorShape extends VectorShape {
    private GeneralPath path = null;

    public PolylineVectorShape() {
        this( 1 );
    }

    public PolylineVectorShape( int weight ) {
        super( weight );
    }

    public void add( float x, float y ) {
        if ( path==null ) {
            path = new GeneralPath();
            path.moveTo( x, y );
        } else {
            path.lineTo( x, y );
        }
    }

    public void add( double x, double y ) {
        add( (float)x, (float)y );
    }

    public Shape generateShape() {
        if ( path!=null ) {
            Shape s = stroke.createStrokedShape( path );
            path = null;
            return s;
        } else
            return null;
    }
    
    public Shape generateShape( double x1, double y1, double x2, double y2 ) {
        path = null;
        add( x1, y1 );
        add( x2, y2 );
        return generateShape();
    }
}

class SimpleVectorShape extends VectorShape {
    private final static boolean DEBUG = false;
    protected double head_size;

    public SimpleVectorShape() {
        this( 1 );
    }

    public SimpleVectorShape( int weight ) {
        super( weight );
        head_size = weight*5.0;
    }

    public Shape generateShape( double x1, double y1, double x2, double y2 ) {
        double mx = x2 - x1;
        double my = y2 - y1;
        double b = Math.sqrt( mx*mx + my*my );
        if ( Math.abs( b )<1e-6 )
            return null;
        // mx, my = Einheitsvektor
        mx = mx / b;
        my = my / b;
        // nx, ny = Normalenvektor
        double nx =  my;
        double ny = -mx;
        // l = Länge Pfeilspitze
        double hl = Math.min( 2*head_size/3, b );

        if ( DEBUG )
            System.out.println( "SimpleVectorShape: mx="+mx+" my="+my+
                                " b="+b+" nx="+nx+" ny="+ny+
                                " x1="+x1+" y1="+y1+" x2="+x2+" y2="+y2 );

        GeneralPath path = new GeneralPath();

        // Pfeilschaft
        path.moveTo( (float)x1, (float)y1 );
        path.lineTo( (float)x2, (float)y2 );

        // Pfeilspitze
        path.moveTo( (float)(x2 - hl*mx - nx*head_size/2),
                     (float)(y2 - hl*my - ny*head_size/2) );
        path.lineTo( (float)x2,
                     (float)y2 );
        path.lineTo( (float)(x2 - hl*mx + nx*head_size/2),
                     (float)(y2 - hl*my + ny*head_size/2) );

        return stroke.createStrokedShape( path );
    }  
}

class BallVectorShape extends SimpleVectorShape {
    public BallVectorShape() {
        super();
    }

    public BallVectorShape( int weight ) {
        super( weight );
    }

    public Shape generateShape( double x1, double y1, double x2, double y2 ) {
        // Schaft
        Shape s = stroke.createStrokedShape( new Line2D.Double( x1, y1, x2, y2 ) );
        // Bommel
        try {
            GeneralPath p = (GeneralPath)s;
            p.append( new Ellipse2D.Double( x2-head_size/2, y2-head_size/2,
                                            head_size, head_size ),
                      false );
            // das folgende tut irgendwie nicht *schnueff*
            p.setWindingRule( GeneralPath.WIND_NON_ZERO );
        } catch ( Exception e ) {
        }
        
        return s;
    }
}

// ---------------------------------------------------------------------

class PosState {
    public double xf, yf, angle;
    public CoordTransformer ct;

    public PosState( double x, double y, double a ) {
        this( x, y, a, new CoordTransformer( null ) );
    }
    
    public PosState( double x, double y, double a, CoordTransformer t ) {
        xf = x;
        yf = y;
        angle = a;
        ct = t;
    }

    public double getX() {
        return xf;
    }

    public double getY() {
        return yf;
    }
}

abstract class Position {
    protected boolean relative;
    protected Point2D pFrom, pTo;

    public Position() {
        this( false );
    }

    public Position( boolean rel ) {
        relative = rel;
        pFrom = new Point2D.Double();
        pTo = new Point2D.Double();
    }

    public void setPos( double x_r, double y_phi ) {
    }

    public boolean isRelative() {
        return relative;
    }

    public void setPos( double x_r, double y_phi, boolean rel ) {
        setPos( x_r, y_phi );
        relative = rel;
    }

    public Shape generateShape( VectorShape shape, PosState state ) {
        return null;
    }
}

class PolarPos extends Position {
    double r, phi;

    public PolarPos( double r, double phi, boolean rel ) {
        setPos( r, phi, rel );
    }

    public void setPos( double x_r, double y_phi ) {
        r = x_r;
        phi = y_phi;
    }

    public double getR() {
        return r;
    }

    public double getPhi() {
        return phi;
    }

    public Shape generateShape( VectorShape shape, PosState state ) {
        double angle = phi;
        if ( relative )
            angle += state.angle;
        pFrom.setLocation( state.xf, state.yf );
        state.xf = state.xf + r*Math.cos( angle );
        state.yf = state.yf - r*Math.sin( angle );
        state.angle = angle;
        pTo.setLocation( state.xf, state.yf );
        state.ct.convert( pFrom );
        state.ct.convert( pTo );
        return shape.generateShape( pFrom.getX(), pFrom.getY(),
                                    pTo.getX(), pTo.getY() );
    }
}

class CartesianPos extends Position {
    double x, y;

    public CartesianPos( double x, double y, boolean rel ) {
        setPos( x, y, rel );
    }

    public void setPos( double x_r, double y_phi ) {
        x = x_r;
        y = y_phi;
    }

    public double getX() {
        return x;
    }

    public double getY() {
        return y;
    }

    public Shape generateShape( VectorShape shape, PosState state ) {
        double xt = x;
        double yt = y;
        if ( relative ) {
            xt += state.xf;
            yt += state.yf;
        }
        Shape retval;
        if ( Math.abs( xt-state.xf )==0.0 && Math.abs( yt-state.yf )==0.0 )
            retval =  null;
        else {
            pFrom.setLocation( state.xf, state.yf );
            pTo.setLocation( xt, yt );
            state.ct.convert( pFrom );
            state.ct.convert( pTo );
            retval = shape.generateShape( pFrom.getX(), pFrom.getY(),
                                          pTo.getX(), pTo.getY() );
        }
        state.xf = xt;
        state.yf = yt;
        return retval;
    }
}
