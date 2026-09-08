package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.BasicStroke;
import java.awt.Color;
import java.awt.Component;
import java.awt.Cursor;
import java.awt.Dimension;
import java.awt.Graphics;
import java.awt.Graphics2D;
import java.awt.GridBagConstraints;
import java.awt.GridBagLayout;
import java.awt.Point;
import java.awt.Stroke;
import java.awt.Toolkit;
import java.awt.event.AdjustmentEvent;
import java.awt.event.AdjustmentListener;
import java.awt.event.ComponentAdapter;
import java.awt.event.ComponentEvent;
import java.awt.event.MouseAdapter;
import java.awt.event.MouseEvent;
import java.awt.event.MouseMotionAdapter;
import java.util.Observable;

import javax.swing.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.*;


//
// Zugriff auf Position �ber int getValueX() und int getValueY()
//
public class TouchpadWidget extends InteractiveWidgetBase {
    final static private Dimension MIN_SIZE = new Dimension( 80, 80 );
    final static public String ATTR_XMIN = "xmin";
    final static public String ATTR_XMAX = "xmax";
    final static public String ATTR_XINC = "xinc";
    final static public String ATTR_YMIN = "ymin";
    final static public String ATTR_YMAX = "ymax";
    final static public String ATTR_YINC = "yinc";
    final static public String ATTR_FETCHED = "fetched";
    final static public String ATTR_GRID  = "grid";

    private double minX = -1.0;
    private double maxX = 1.0;
    private double minY = -1.0;
    private double maxY = 1.0;

    private boolean fetched = false;

    public TouchpadWidget() {
        add( setInteractiveComponent( new Touchpad( minX, maxX,
                                                    minY, maxY ) ) );
    }

    public TouchpadWidget( WidgetModel model ) {
        super( model );
    }

    protected void setup() {
        getPad().addListener( new TouchpadAction() );
        super.setup();
    }

    protected Touchpad getPad() {
        return (Touchpad)getInteractiveComponent();
    }

    public void initializeModel( WidgetModel wm, Point pos, Dimension size ) {
        super.initializeModel( wm, pos, size );
        wm.setDouble( ATTR_XMIN, minX );
        wm.setDouble( ATTR_XMAX, maxX );
        wm.setDouble( ATTR_YMIN, minY );
        wm.setDouble( ATTR_YMAX, maxY );
    }

    public ContextMenu getContextMenu() {
        ContextMenu m = super.getContextMenu();
        m.addCheckBox( LT( "Draw grid" ), ATTR_GRID );
        return m;
    }

    public Color getPreferredColor() {
        return LIGHT_GRAY;
    }

    public Dimension getMinimumSize() {
        return MIN_SIZE;
    }

    protected void update( Observable o ) {
        super.update( o );
        getPad().setBackground( getColor() );

        WidgetModel m = getModel();
        minX = m.getDouble( ATTR_XMIN, 0.0 );
        maxX = m.getDouble( ATTR_XMAX, 1.0 );
        minY = m.getDouble( ATTR_YMIN, 0.0 );
        maxY = m.getDouble( ATTR_YMAX, 1.0 );
        getPad().setGridMode(  m.getBoolean( ATTR_GRID, false ) );
        boolean b = m.getBoolean( ATTR_FETCHED, false );
        if ( b!=fetched ) {
            fetched = b;
            getPad().setFetchMode( fetched );
        }
    }

    protected double scaleX( double val ) {
        return minX + val*(maxX-minX);
    }

    protected double scaleY( double val ) {
        return minY + val*(maxY-minY);
    }

    protected void setValue( int n, double d ) {
        if ( getModel()!=null )
            getModel().setDouble( ATTR_VALUE+n, d );
    }

    protected double getValue( int n ) {
        if ( getModel()!=null )
            return getModel().getDouble( ATTR_VALUE+n );
        else
            return 0.0;
    }

    public void setDesignMode( boolean design ) {
        super.setDesignMode( design );
    }

    class TouchpadAction implements TouchpadListener {
        public void valueChanged( Component source, int axis, double value ) {
            setValue( axis, axis==0?scaleX( value ):scaleY( value ) );
        }

        public void stateChangeRequest( Component source, int state ) {
            System.out.println( "State change requested: "+state );
            getModel().setBoolean( ATTR_FETCHED, state==1 );
        }
    }
}

interface TouchpadListener {
    public void valueChanged( Component source, int axis, double value );
    public void stateChangeRequest( Component source, int state );
}

class Touchpad extends JPanel {
    public final static int X_AXIS = 0;
    public final static int Y_AXIS = 1;

    private JScrollBar sbH;
    private JScrollBar sbV;
    private TouchPanel t;
    private TouchpadListener listener;

    public Touchpad( double minX, double maxX, double minY, double maxY ) {
        sbH = new JScrollBar( JScrollBar.HORIZONTAL, 0, 0, 0, 1 );
        sbV = new JScrollBar( JScrollBar.VERTICAL, 0, 0, 0, 1 );
        t = new TouchPanel( this, minX, maxX, minY, maxY );
        sbH.addAdjustmentListener( new AdjustmentListener(){
                public void adjustmentValueChanged( AdjustmentEvent e ) {
                    int x = e.getValue();
                    t.setValueX(x);
                    fireValueEvent( X_AXIS, getValueX() );
                }} );

        sbV.addAdjustmentListener( new AdjustmentListener(){
                public void adjustmentValueChanged( AdjustmentEvent e ) {
                    int y = e.getValue();
                    t.setValueY(y);
                    fireValueEvent( Y_AXIS, getValueY() );
                }} );

        t.addComponentListener( new ComponentAdapter(){
                public void componentResized( ComponentEvent e ) {
                    sbH.setMaximum( t.getWidth() );
                    sbV.setMaximum( t.getHeight() );
                }} );

        GridBagLayout gridbag = new GridBagLayout();
        GridBagConstraints c = new GridBagConstraints();
        setLayout( gridbag );
        c.fill = GridBagConstraints.BOTH;
        c.weightx = 1.0;
        c.weighty = 1.0;
        gridbag.setConstraints( t, c );
        add( t );
        add( sbV );
        c.weightx = 0;
        c.weighty = 0;
        c.fill = GridBagConstraints.HORIZONTAL;
        gridbag.setConstraints( sbH, c );
        c.fill = GridBagConstraints.VERTICAL;
        c.gridwidth = GridBagConstraints.REMAINDER;
        gridbag.setConstraints( sbV, c );
        add( sbH );
    }

    public void addListener( TouchpadListener l ) {
        listener = l;
    }

    protected void fireValueEvent( int axis, double value ) {
        listener.valueChanged( this, axis, value );
    }

    protected void fireRequestEvent( int state ) {
        listener.stateChangeRequest( this, state );
    }

    public boolean isFetchMode() {
        return t.isFetchMode();
    }

    public void setFetchMode( boolean mode ) {
        t.setFetchMode( mode );
        sbH.setVisible( !mode );
        sbV.setVisible( !mode );
        revalidate();
    }

    public boolean isGridMode() {
        return t.isGridMode();
    }

    public void setGridMode( boolean mode ) {
        t.setGridMode( mode );
    }

    public void setValue( int x, int y ) {
        sbH.setValue( x );
        sbH.setValue( y );
    }

    public double getValueX() {
        return sbH.getValue()/(double)sbH.getMaximum();
    }

    public double getValueY() {
        return sbV.getValue()/(double)sbV.getMaximum();
    }

    public void setBackground( Color c ) {
        super.setBackground( c );
        if ( t!=null )
            t.setBackground( c );
    }

    protected void setValueX( int x ) {
        sbH.setValue( x );
    }

    protected void setValueY( int y ) {
        sbV.setValue( y );
    }

    /*
     * Das TouchPanel ist die Fl�che, auf der sich die Maus bewegen kann
     */
    protected static class TouchPanel extends JComponent {
        public final static int MARK_SIZE = 7;
        public final static int FILLED_CIRCLE = 1;
        public final static int EMPTY_CIRCLE = 2;

        public final static Stroke boldLine = new BasicStroke( 2 );
        public final static Stroke thinLine = new BasicStroke();

        private static Cursor nullCursor = null;
        private static Cursor defCursor = null;
        private Touchpad pad;
        private int mark = FILLED_CIRCLE;
        private int mouseX;
        private int mouseY;
        private double minX;
        private double minY;
        private double maxX;
        private double maxY;
        private int markX = 0;
        private int markY = 0;
        private boolean fetched = false;
        private boolean grid = false;
        private int gridGap = 30;

        public TouchPanel( Touchpad pad,
                           double minX, double maxX,
                           double minY, double maxY ) {
            this( pad, minX, maxX, 0, minY, maxY, 0 );
        }

        public TouchPanel( Touchpad pad,
                           double minX, double maxX, double valueX,
                           double minY, double maxY, double valueY ) {
            super();
            if ( defCursor==null ) {
                defCursor = new Cursor( Cursor.CROSSHAIR_CURSOR );
                nullCursor = Application.createEmptyCursor();
            }
            setCursor( defCursor );
            setLayout( null );
            this.setBackground( Color.white );
            this.pad = pad;
            this.minX = minX;
            this.minY = minY;
            this.maxX = maxX;
            this.maxY = maxY;

            // Rastergr��e bestimmen
            Dimension screen = Toolkit.getDefaultToolkit().getScreenSize();
            gridGap = (int)(screen.getHeight()/32);
            if ( gridGap<8 )
                gridGap = 8;

            // MouseListener hinzuf�gen
            addMouseListener( new MouseAdapter() {
                    public void mouseClicked( MouseEvent e ) {
                        int button = e.getModifiers();
                        if ( (button & MouseEvent.BUTTON3_MASK)!=0 )
                            fireRequestEvent( fetched?0:1 );
                    }
                    public void mousePressed( MouseEvent e ) {
                        processMouse( e );
                    }} );
            addMouseMotionListener( new MouseMotionAdapter() {
                    public void mouseDragged( MouseEvent e ) {
                        processMouse( e );
                    }
                    public void mouseMoved( MouseEvent e ) {
                        if ( fetched )
                            processMouse( e );
                    }} );
        }

        public void paint( Graphics g ) {
            super.paint( g );
            if ( grid )
                drawGrid( g );
            drawMark( g );
        }

        protected void fireRequestEvent( int state ) {
            pad.fireRequestEvent( state );
        }

        public boolean isFetchMode() {
            return fetched;
        }

        public void setFetchMode( boolean mode ) {
            fetched = mode;
            setCursor( fetched?nullCursor:defCursor );
        }

        public boolean isGridMode() {
            return grid;
        }

        public void setGridMode( boolean mode ) {
            if ( mode!=grid ) {
                grid = mode;
                repaint();
            }
        }

        public void setValueX( int x ) {
            if ( x < 0 )
                x = 0;
            if ( x > getWidth() )
                x = getWidth();
            markX = x;
            repaint();
        }

        public void setValueY( int y ) {
            if ( y < 0 )
                y = 0;
            if ( y > getHeight() )
                y = getHeight();
            markY = y;
            repaint();
        }

        private void processMouse( MouseEvent e ) {
            int button = e.getModifiers();
            mouseX = e.getX();
            mouseY = e.getY();
            /* entweder wir sind im fetched-Modus, dann wird die
             * Position auch ohne gedr�ckte Maustaste ausgewertet, ansonsten
             * nur, wenn die linke Taste gedr�ckt ist (drag-Mode). Ist eine
             * andere Taste gedr�ckt, dann wird das Ereignis ignoriert
             */
            if ( fetched ) {
                if ( button!=0 && button!=MouseEvent.BUTTON1_MASK )
                    return;
            } else {
                if ( (button&MouseEvent.BUTTON1_MASK)==0 )
                    return;
            }
            setValueX( mouseX );
            setValueY( mouseY );
            pad.setValueX( mouseX );
            pad.setValueY( mouseY );
        }

        public void setBounds( int x, int y, int w, int h ) {
            double _w = getWidth();
            double _h = getHeight();
            super.setBounds( x, y, w, h );
            try {
                // Position anpassen
                int _x = (int)(markX*(getWidth()/_w));
                int _y = (int)(markY*(getHeight()/_h));
                setValueX( _x );
                setValueY( _y );
                pad.setValueX( _x );
                pad.setValueY( _y );
            } catch ( Exception e ) {
            }
        }

        private void drawMark( Graphics g ) {
            switch ( mark ) {
            case FILLED_CIRCLE:
                g.fillOval( markX - (int)(MARK_SIZE / 2),
                            markY - (int)(MARK_SIZE / 2),
                            MARK_SIZE, MARK_SIZE );
                break;
            case EMPTY_CIRCLE:
                g.drawOval( markX - (int)(MARK_SIZE / 2),
                            markY - (int)(MARK_SIZE / 2),
                            MARK_SIZE, MARK_SIZE );
                break;
            }
        }

        private void drawGrid( Graphics g ) {
            // Ursprung
            int xOrigin = (int)(((double)getWidth()/(maxX-minX))*(-minX));
            int yOrigin = (int)(((double)getHeight()/(maxY-minY))*(-minY));

            ((Graphics2D)g).setStroke( boldLine );
            g.drawLine( xOrigin, 0, xOrigin, getHeight() );
            g.drawLine( 0, yOrigin, getWidth(), yOrigin );
            ((Graphics2D)g).setStroke( thinLine );

            // senkrechte Rasterlinien
            for ( int x = xOrigin; x < getWidth(); x += gridGap ) {
                g.drawLine( x, 0, x, getHeight() );
            }

            for ( int x = xOrigin; x > 0; x -= gridGap ) {
                g.drawLine( x, 0, x, getHeight() );
            }

            // waagrechten Rasterlinien
            for ( int y = yOrigin; y < getHeight(); y += gridGap ) {
                g.drawLine( 0, y, getWidth(), y );
            }

            for ( int y = yOrigin; y > 0; y -= gridGap ) {
                g.drawLine( 0, y, getWidth(), y );
            }
        }
    }
}
