package de.uniwuerzburg.physik.pakma.gui.widget;


import java.awt.Dimension;
import java.awt.Point;
import java.awt.event.AdjustmentEvent;
import java.awt.event.AdjustmentListener;
import java.util.Observable;
import java.text.*;

import javax.swing.JScrollBar;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;

public class ScrollbarWidget extends InteractiveWidgetBase {
    private final static boolean DEBUG = false;
    public final static String ATTR_MIN = "min";
    public final static String ATTR_MAX = "max";
    public final static String ATTR_INC = "increment";
    public final static String ATTR_MIN_LABEL = "minlabel";
    public final static String ATTR_MAX_LABEL = "maxlabel";
    public final static String ATTR_VALUE_LABEL = "valuelabel";
    public final static String ATTR_MIN_LABEL_PRE = "minlabelpre";
    public final static String ATTR_MIN_LABEL_POST = "minlabelpost";
    public final static String ATTR_MAX_LABEL_PRE = "maxlabelpre";
    public final static String ATTR_MAX_LABEL_POST = "maxlabelpost";
    public final static String ATTR_VALUE_LABEL_PRE = "valuelabelpre";
    public final static String ATTR_VALUE_LABEL_POST = "valuelabelpost";
    public final static String ATTR_INTVALUE = "intvalue";
    public final static String ATTR_RANGE_FORMAT = "rangeformat";
    protected double sbMin = 0.0;
    protected double sbMax = 100.0;
    protected double sbInc = 1.0;
    private Object sbVal = null; 
    protected String attrFormat = null;
    protected NumberFormat numFormat = new DecimalFormat( "0" );

    public ScrollbarWidget() {
        add( setInteractiveComponent( new Scrollbar() ) );
    }

    public ScrollbarWidget( WidgetModel model ) {
        super( model );
    }

    protected void setup() {
        getBar().addAdjustmentListener( new ScrollbarAction() );
        getBar().getModel().setExtent( 0 );
        super.setup();
    }

    protected ContextSubmenu getLabelSubMenu( ContextMenu m ) {
        return null;
    }

    public void initializeModel( WidgetModel wm, Point pos, Dimension size ) {
        super.initializeModel( wm, pos, size );
        wm.setDouble( ATTR_MIN, sbMin = 0.0 );
        wm.setDouble( ATTR_MAX, sbMax = 100.0 );
        wm.setDouble( ATTR_INC, sbInc = 1.0 );
        wm.setInt( ATTR_INTVALUE, 0 );
        wm.setString( ATTR_RANGE_FORMAT, "0" );
    }

    protected Scrollbar getBar() {
        return (Scrollbar)getInteractiveComponent();
    }

    public ContextMenu getContextMenu() {
        return super.getContextMenu();
    }

    public ContextSubmenu getLabelSubMenu() {
        return null;
    }

    public PropertyDialog createPropertyDialog() {
        Model model = getModel();
        PropertyDialog pd = super.createPropertyDialog();
        if ( pd==null )
            pd = new PropertyDialog( model );
        pd.addSheet( new ScrollBarDialogSheet( pd, LT( "Properties" ) ),
                     PropertyDialog.FRONT );
        return pd;
    }

    protected void update( Observable o ) {
        super.update( o );
        if ( getBar()!=null ) {
            WidgetModel m = getModel();
            Scrollbar sb = getBar();

            sbMin = m.getDouble( ATTR_MIN );
            sbMax = m.getDouble( ATTR_MAX );
            sbInc = m.getDouble( ATTR_INC );
            int range = (int)Math.round( (sbMax-sbMin)/sbInc );
            if ( range!=getBar().getMaximum() )
                getBar().setMaximum( range );

            int n;
            Object oVal = m.get( ATTR_VALUE, null );
            if ( oVal!=null && oVal!=sbVal && sbVal!=null ) {
                n = toIntValue( getDoubleValue() );
            } else {
                n = getValue();
            }
            if ( sb.getOrientation()==JScrollBar.VERTICAL )
                n = invertValue( n );
            if ( n!=sb.getValue() )
                sb.setValue( n );
            if ( DEBUG )
                System.out.println( "ScrollbarWidget.update: i="+n );
            sbVal = oVal;

            String nf = m.getString( ATTR_RANGE_FORMAT, null );
            if ( nf==null )
                numFormat = NumberFormat.getInstance();
            else if ( nf!=attrFormat ) {
                attrFormat = nf;
                try {
                    numFormat = new DecimalFormat( attrFormat );
                } catch ( Exception e ) {
                    numFormat = NumberFormat.getInstance();
                }
            }
        }
    }

    protected double getMin() {
        return sbMin;
    }

    protected double getMax() {
        return sbMax;
    }

    protected double getInc() {
        return sbInc;
    }

    protected int invertValue( int value ) {
        Scrollbar b = getBar();
        if ( b!=null ) {
            return b.getMinimum()+b.getMaximum()-value;
        } else
            return value;
    }
    
    public int getVisibleAmount() {
        return getBar()!=null?getBar().getVisibleAmount():10;
    }
    
    protected double invertDoubleValue( double value ) {
        return sbMin+sbMax-value;
    }
    
    protected int toIntValue( double d ) {
        try {
            return (int)Math.round( (d-sbMin)/sbInc );
        } catch ( Exception e ) {
            return 0;
        }
    }
    
    public void setValue( int value ) {
        Scrollbar b = getBar();
        if ( b!=null && b.getOrientation()==JScrollBar.VERTICAL ) {
            value = invertValue( value );
        }
        WidgetModel m = getModel();
        if ( m!=null ) {
            m.beginTransaction();
            try {
                if ( DEBUG )
                    System.out.println( "ScrollbarWidget.setValue: "
                                        +"d="+(sbMin+value*sbInc)+" i="+value );
                m.setDouble( ATTR_VALUE, sbMin+value*sbInc );
                m.setInt( ATTR_INTVALUE, value );
            } finally {
                m.endTransaction();
            }
        }
    }
    
    protected int scrollbarPositionFromValue( double n ) {
        return (int)((n-sbMin+sbInc/2.0)/sbInc);
    }
    
    protected int getValue() {
        return getModel().getInt( ATTR_INTVALUE );
    }

    protected double getDoubleValue() {
        return getModel().getDouble( ATTR_VALUE );
    }
    
    protected String provideBarLabel( int position ) {
        String pre = "", post = "", value = "";
        boolean on = false;

        switch ( position ) {
            case TOP:
                if ( on = model.getBoolean( ATTR_MAX_LABEL ) ) {
                    pre = model.getString( ATTR_MAX_LABEL_PRE );
                    post = model.getString( ATTR_MAX_LABEL_POST );
                    value = numFormat.format( sbMax );
                }
                break;
            case BOTTOM:
                if ( on = model.getBoolean( ATTR_MIN_LABEL ) ) {
                    pre = model.getString( ATTR_MIN_LABEL_PRE );
                    post = model.getString( ATTR_MIN_LABEL_POST );
                    value = numFormat.format( sbMin );
                }
                break;
            case RIGHT:
                if ( on = model.getBoolean( ATTR_VALUE_LABEL ) ) {
                    pre = model.getString( ATTR_VALUE_LABEL_PRE );
                    post = model.getString( ATTR_VALUE_LABEL_POST );
                    value = numFormat.format( getDoubleValue() );
                }
                break;
            default:
                return "";
        }
        return on?(pre+value+post):"";
    }

    protected String provideLabelText( int position ) {
        Scrollbar b = getBar();
        if ( b.getOrientation()==JScrollBar.HORIZONTAL ) {
            switch ( position ) {
                case RIGHT: position = TOP; break;
                case TOP: position = LEFT; break;
                case LEFT: position = BOTTOM; break;
                case BOTTOM: position = RIGHT; break;
            }
        }
        return provideBarLabel( position );
    }

    class ScrollbarAction implements AdjustmentListener {
        public void adjustmentValueChanged( AdjustmentEvent e ) {
            setValue( e.getValue() );
        }
    }
}

class Scrollbar extends JScrollBar {
    public Scrollbar() {
        super( VERTICAL, 0, 1, 0, 100 );
    }

    public void setBounds( int x, int y, int w, int h ) {
        if ( getX()!=x || getY()!=y || getWidth()!=w || getHeight()!=h ) {
            int orient = getOrientation();
            // --- BEGIN WORK-AROUND ---
            // komischerweise reagiert JScrollBar nur dann auf
            // setBounds(), wenn sich gleichzeitig die Orientierung
            // �ndert. Daher wird also brutal die Orientierung zweimal
            // umgestellt, sie ist damit also ganz sicher ver�ndert
            // worden. Falls dieser Bug aus Swing verschwunden ist,
            // k�nnen die n�chsten drei Zeilen gel�scht werden:
            setOrientation( VERTICAL );
            setOrientation( HORIZONTAL );
            setOrientation( orient );
            // --- END WORK-AROUND ---
            int o = (w<=h?VERTICAL:HORIZONTAL);
            if ( orient!=o ) {
                setOrientation( o );
            }
        }
        super.setBounds( x, y, w, h );
    }
}

