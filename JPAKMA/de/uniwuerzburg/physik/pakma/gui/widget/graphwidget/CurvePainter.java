//
//  CurvePainter.java
//  jpakma
//
//  Created by Stefan Schönberger on Thu May 20 2004.
//  Copyright (c) 2004 Stefan Schönberger. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.gui.widget.graphwidget;

import java.awt.*;
import java.awt.geom.Point2D;
import java.util.Vector;
import de.uniwuerzburg.physik.pakma.gui.util.DashStroke;
import de.uniwuerzburg.physik.pakma.util.LocalizedStrings;

public class CurvePainter {
    private final static boolean DEBUG = false;
    private final static Point2D ZERO = new Point2D.Double( 0.0, 0.0 );
    public final static int SHAPE_CIRCLE_FILLED = 0;
    public final static int SHAPE_CIRCLE_OUTLINED = 1;
    public final static int SHAPE_SQUARE_FILLED = 2;
    public final static int SHAPE_SQUARE_OUTLINED = 3;
    public final static int SHAPE_TRIANGLE_FILLED = 4;
    public final static int SHAPE_TRIANGLE_OUTLINED = 5;
    public final static int SHAPE_X_CROSS = 6;
    public final static int SHAPE_PLUS_CROSS = 7;
    public final static int SHAPE_RHOMBUS_FILLED = 8;
    public final static int SHAPE_RHOMBUS_OUTLINED = 9;
    public final static int SHAPE_DOT = 10;
    public final static int SHAPE_NO_DOT = 11;
    
    protected final static DotShape shapes[] = {
        new FilledCircleDot(),
        new CircleDot(),
        new FilledSquareDot(),
        new SquareDot(),
        new FilledTriangleDot(),
        new TriangleDot(),
        new XCrossDot(),
        new PlusCrossDot(),
        new FilledRhombusDot(),
        new RhombusDot(),
        new SimpleDot(),
        new EmptyDot()
    };

    // nur solange nötig, bis geklärt ist, warum die y-Achse gespiegelt ist
    private Point2D tmpPoint = new Point2D.Double();
    private final static boolean Y_FIX = true;
    
    public final static int DEFAULT_SIZE = 7;
    public final static float DEFAULT_LINE_WIDTH = 1.0f;
    public final static int DEFAULT_DOT_SHAPE = SHAPE_CIRCLE_FILLED;

    private int shape = DEFAULT_DOT_SHAPE;
    private int dotSize = DEFAULT_SIZE;
    private int halfDotSize = DEFAULT_SIZE/2;
    private float lineWidth = DEFAULT_LINE_WIDTH;
    private Stroke dashStroke = null;
    private Stroke fullStroke = null;
    private String dashes = null;
    private Color dotColor = Color.red;
    private Color lineColor = Color.red;

    public CurvePainter() {
        this( SHAPE_CIRCLE_FILLED, null, null );
    }
    
    public CurvePainter( int shape, Color dot, Color line ){
        setShape( shape );
        setDotColor( dot );
        setLineColor( line );
    }

    /**
     * Größe des Punktes setzen
     **/
    public void setDotSize( int size ) {
        // Immer ungerade Größe nehmen, damit das Zentrum genau in der
        // Mitte des Objekts liegt
        if ( (size&1)==0 )
            size += 1;
        if ( size<0 )
            size = DEFAULT_SIZE;
        else if ( size<3 )
            size = 3;
        else if ( size>33 )
            size = 33;
        dotSize = size;
        halfDotSize = size/2;
    }

    public int getDotSize() {
        return dotSize;
    }

    public void setLineWidth( float width ) {
        if ( width<=0.0f )
            width = DEFAULT_LINE_WIDTH;
        else if ( width>16.0f )
            width = 16.0f;
        if ( width!=lineWidth ) {
            lineWidth = width;
            fullStroke = null;
        }
    }

    public float getLineWidth() {
        return lineWidth;
    }

    public boolean setLineDashes( String s ) {
        if ( s!=dashes ) {
            dashes = s;
            fullStroke = null;
            return true;
        }
        return false;
    }

    public String getLineDashes() {
        return dashes;
    }

    /**
     * Form des Punktes setzen
     **/
    public void setShape( int index ) {
        if ( index>=0 && index<shapes.length )
            shape = index;
    }

    /**
     * Form des Punktes zurueckgeben
     **/
    public int getShape() {
        return shape;
    }

    /**
     * Setzt Farbe der Punkte
     **/
    public void setDotColor( Color c ) {
        dotColor = c==null?Color.red:c;
    }
    
    /**
     * Gibt Farbe der Punkte zurück
     **/
    public Color getDotColor() {
        return dotColor;
    }

    /**
     * Setzt Farbe der Verbindungslinie
     **/
    public void setLineColor( Color c ) {
        lineColor = c==null?Color.red:c;
    }

    /**
     * Gibt Farbe der Verbindungslinie zurück
     **/
    public Color getLineColor() {
        return lineColor;
    }

    /**
     * Gibt eine Punktform zurück (z.B. um sie in einem Menü anzuzeigen)
     **/
    public static DotShape getShape( int shape ) {
        if ( shape>=0 && shape<shapes.length )
            return shapes[shape];
        else
            return null;
    }

    /**
     * Gibt den Namen einer Punktform zurück
     **/
    public static String getShapeDescription( int shape ) {
        if ( shape>=0 && shape<shapes.length )
            return shapes[shape].getName();
        else
            return null;
    }
    
    /**
     * Gibt die Namen aller Punktformen zurück
     **/
    public static String[] getShapeDescriptions() {
    	String result[] = new String[shapes.length];
        for ( int i=0; i<shapes.length; i++ )
            result[i] = shapes[i].getName();
    	return result;
    }

    /**
     * Einen isolierten Punkt zeichnen
     **/
    public void drawDot( Graphics g, int x, int y ) {
        g.setColor( dotColor );
        shapes[shape].draw( g, x-halfDotSize, y-halfDotSize, dotSize, dotSize );
    }

    public void drawCurve( Graphics2D g, Vector data, GraphScale scale,
                           int from, int to, boolean drawLines ) {
        int count = data.size();

        if ( DEBUG )
            System.out.println( "\ndrawCurve: from="+from+" to="+to+" data size="+count );

        if ( scale==null || data==null || count<=0 || from>=count || to<from )
            return;

        int idx = from;
        DotShape shape = shapes[this.shape];

        if ( from<0 )
            from = 0;
        if ( to>=count )
            to = count-1;

        Stroke defStroke = g.getStroke();
        if ( fullStroke==null ) {
            if ( dashes!=null ) {
                dashStroke = new DashStroke( dashes, lineWidth );
                fullStroke = new BasicStroke( lineWidth,
                                              BasicStroke.CAP_ROUND,
                                              BasicStroke.JOIN_BEVEL );
            } else {
                dashStroke = new BasicStroke( lineWidth,
                                              BasicStroke.CAP_ROUND,
                                              BasicStroke.JOIN_BEVEL );
                fullStroke = dashStroke;
            }
        }

        if ( drawLines ) {
            Point2D pt;
            try {
                pt = (Point2D)data.elementAt( idx++ );
            } catch ( Exception e ) {
                pt = ZERO;
            }
            if ( Y_FIX ) {
                tmpPoint.setLocation( pt.getX(), -pt.getY() );
                pt = tmpPoint;
            }
            Point2D prev = scale.getScaledPoint( pt );
            while ( idx<=to ) {
                try {
                    pt = (Point2D)data.elementAt( idx++ );
                    if ( Y_FIX ) {
                        tmpPoint.setLocation( pt.getX(), -pt.getY() );
                        pt = tmpPoint;
                    }
                    pt = scale.getScaledPoint( pt );
                    g.setColor( lineColor );
                    g.setStroke( dashStroke );
                    g.drawLine( (int)prev.getX(), (int)prev.getY(),
                                (int)pt.getX(), (int)pt.getY() );
                    g.setColor( dotColor );
                    g.setStroke( fullStroke );
                    shape.draw( g, (int)prev.getX()-halfDotSize, (int)prev.getY()-halfDotSize, dotSize, dotSize );
                    if ( DEBUG )
                        System.out.println( "drawCurve: idx="+(idx-2)+" pt="+pt.getX()+"/"+pt.getY() );
                    prev = pt;
                } catch ( Exception e ) {
                    System.err.println( "drawCurve: Exception: "+e.getMessage() );
                }
            }
            g.setStroke( fullStroke );
            shape.draw( g, (int)prev.getX()-halfDotSize, (int)prev.getY()-halfDotSize, dotSize, dotSize );
            if ( DEBUG )
                System.out.println( "drawCurve: idx="+(idx-1)+" pt="+pt.getX()+"/"+pt.getY() );
        } else {
            g.setColor( dotColor );
            g.setStroke( fullStroke );
            while ( idx<=to ) {
                try {
                    Point2D pt = (Point2D)data.elementAt( idx++ );
                    if ( Y_FIX ) {
                        tmpPoint.setLocation( pt.getX(), -pt.getY() );
                        pt = tmpPoint;
                    }
                    pt = scale.getScaledPoint( pt );
                    shape.draw( g, (int)pt.getX()-halfDotSize, (int)pt.getY()-halfDotSize, dotSize, dotSize );
                    if ( DEBUG )
                        System.out.println( "drawCurve: idx="+(idx-1)+" pt="+pt.getX()+"/"+pt.getY() );
                } catch ( Exception e ) {
                    System.err.println( "drawCurve: Exception: "+e.getMessage() );
                }
            }
        }
        g.setStroke( defStroke );
    }

    public void drawCurve( Graphics2D g, Vector data, GraphScale scale,
                           int from, boolean drawLines ) {
        if ( data!=null )
            drawCurve( g, data, scale, from, data.size()-1, drawLines );
    }

    public void drawCurve( Graphics2D g, Vector data, GraphScale scale,
                           boolean drawLines ) {
        if ( data!=null )
            drawCurve( g, data, scale, 0, data.size()-1, drawLines );
    }
}

// ----------------------------------------------------------------

abstract class DotShape {
    abstract public void draw( Graphics g, int x, int y, int w, int h );
    abstract public String getName();
    public final static String LT( String text ) {
        return LocalizedStrings.get( text );
    }
}

class EmptyDot extends DotShape {
    public void draw( Graphics g, int x, int y, int w, int h ) {
    }
    
    public String getName() {
        return LT( "No dot" );
    }
}

class SimpleDot extends DotShape {
    public void draw( Graphics g, int x, int y, int w, int h ) {
        g.fillRect( x+w/2, y+h/2, 1, 1 );
    }

    public String getName() {
        return LT( "Dot" );
    }
}

class CircleDot extends DotShape {
    public void draw( Graphics g, int x, int y, int w, int h ) {
        g.drawOval( x, y, w-1, h-1 );
    }

    public String getName() {
        return LT( "Circle" );
    }
}

class FilledCircleDot extends DotShape {
    public void draw( Graphics g, int x, int y, int w, int h ) {
        g.fillOval( x, y, w-1, h-1 );
    }

    public String getName() {
        return LT( "Filled circle" );
    }
}

class SquareDot extends DotShape {
    public void draw( Graphics g, int x, int y, int w, int h ) {
        g.drawRect( x, y, w-1, h-1 );                    
    }

    public String getName() {
        return LT( "Square" );
    }
}

class FilledSquareDot extends DotShape {
    public void draw( Graphics g, int x, int y, int w, int h ) {
        g.fillRect( x, y, w-1, h-1 );
    }

    public String getName() {
        return LT( "Filled square" );
    }
}

class XCrossDot extends DotShape {
    public void draw( Graphics g, int x, int y, int w, int h ) {
        g.drawLine( x, y, x+w-1, y+h-1 );
        g.drawLine( x+w-1, y, x, y+h-1 );
    }

    public String getName() {
        return LT( "X cross" );
    }
}

class PlusCrossDot extends DotShape {
    public void draw( Graphics g, int x, int y, int w, int h ) {
        g.drawLine( x, y+h/2, x+w-1, y+h/2 );
        g.drawLine( x+w/2, y, x+w/2, y+h-1 );
    }

    public String getName() {
        return LT( "+ cross" );
    }
}

abstract class PolygonDotShape extends DotShape {
    abstract protected void drawPolygon( Graphics g, int[] x, int[] y );
}

abstract class TriangleDotBase extends PolygonDotShape {
    public void draw( Graphics g, int x, int y, int w, int h ) {
        int[] _x = { x, x+w-1, x+w/2 };
        int[] _y = { y, y, y+h-1 };
        drawPolygon( g, _x, _y );
    }
}

class TriangleDot extends TriangleDotBase {
    protected void drawPolygon( Graphics g, int[] x, int[] y ) {
        g.drawPolygon( x, y, x.length );
    }

    public String getName() {
        return LT( "Triangle" );
    }
}

class FilledTriangleDot extends TriangleDotBase {
    protected void drawPolygon( Graphics g, int[] x, int[] y ) {
        g.fillPolygon( x, y, x.length );
    }

    public String getName() {
        return LT( "Filled triangle" );
    }
}

abstract class RhombusDotBase extends PolygonDotShape {
    public void draw( Graphics g, int x, int y, int w, int h ) {
        int[] _x = { x, x+w/2, x+w-1, x+w/2 };
        int[] _y = { y+h/2, y+h-1, y+h/2, y };
        drawPolygon( g, _x, _y );
    }
}

class RhombusDot extends RhombusDotBase {
    protected void drawPolygon( Graphics g, int[] x, int[] y ) {
        g.drawPolygon( x, y, x.length );
    }

    public String getName() {
        return LT( "Diamond" );
    }
}

class FilledRhombusDot extends RhombusDotBase {
    protected void drawPolygon( Graphics g, int[] x, int[] y ) {
        g.fillPolygon( x, y, x.length );
    }

    public String getName() {
        return LT( "Filled diamond" );
    }
}
