package de.uniwuerzburg.physik.pakma.gui.widget;


import java.awt.Color;
import java.awt.Graphics;
import java.awt.event.MouseListener;
import java.awt.event.MouseMotionListener;
import javax.swing.AbstractButton;
import javax.swing.JComponent;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.util.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;


/**
 * InteractiveWidgetBase ist die Basisklasse aller interaktiven
 * Widgets wie zum Beispiel Kn�pfe oder Rollbalken.
 *
 * @version $Revision: 1.26 $
 **/

public abstract class InteractiveWidgetBase extends LabeledWidget {
    private final static boolean DEBUG = false;
    public final static Color LIGHT_GRAY = new Color( 231, 231, 231 );
    public final static String ATTR_VALUE = "value";

    private JComponent interactiveComp = null;
    private JComponent coverComp = null;

    public InteractiveWidgetBase() {
        super();
    }

    public InteractiveWidgetBase( WidgetModel model ) {
        super( model );
    }

    public Color getPreferredColor() {
        return Color.black;
    }
    
    protected void paintBackground( Graphics g ) {
    }

    protected void paintBorder( Graphics g ) {
    }

    public void paintComponent( Graphics g ) {
        if ( DEBUG && isDesignMode() ) {
            g.setColor( Color.yellow );
            g.fillRect( 0, 0, getWidth(), getHeight() );
        }
        super.paintComponent( g );
    }

    protected Color getLabelColor( int position ) {
        return color;
    }
    
    public JComponent getInteractiveComponent() {
        return interactiveComp;
    }

    public JComponent setInteractiveComponent( JComponent comp ) {
        interactiveComp = comp;
        setBounds( getBounds() );
        return interactiveComp;
    }

    public void setDesignMode( boolean design ) {
        super.setDesignMode( design );
        if ( isDesignMode() ) {
            if ( coverComp==null ) {
                coverComp = new CoverComponent( this );
                add( coverComp, 0 );
            }
        } else {
            if ( coverComp!=null ) {
                remove( coverComp );
                coverComp = null;
            }
        }
        if ( interactiveComp instanceof AbstractButton )
            ((AbstractButton)interactiveComp).setEnabled( !isDesignMode() );
        setBounds( getBounds() );
    }

    protected void addInteractiveWidgetDialogSheets( PropertyDialog dlg ) {
    }

    public PropertyDialog createPropertyDialog() {
        Model model = getModel();
        PropertyDialog pd = super.createPropertyDialog();
        if ( pd == null )
            pd = new PropertyDialog(model);
        addInteractiveWidgetDialogSheets( pd );
        pd.addSheet( new OnChangeScriptSheet( pd, LT( "Event script" ) ) ); 
        return pd;
    }			
    
    protected void setup() {
        super.setup();
        setDesignMode( isDesignMode() );
    }

    public void setBounds( int x, int y, int w, int h ) {
        super.setBounds( x, y, w, h );
        if ( getInteractiveComponent()!=null ) {
            interactiveComp.setBounds( 0, 0, w, h );
            interactiveComp.revalidate();
        }
        if ( coverComp!=null )
            coverComp.setBounds( 0, 0, w, h );
    }

    protected void setValue( int n ) {
        if ( getModel()!=null )
            getModel().setInt( ATTR_VALUE, n );
    }

    protected int getValue() {
        if ( getModel()!=null )
            return getModel().getInt( ATTR_VALUE );
        else
            return 0;
    }

    public void addMouseListener( MouseListener l ) {
        super.addMouseListener( l );
        if ( getInteractiveComponent()!=null )
            getInteractiveComponent().addMouseListener(
                                new MouseEventForwardAdapter( this, l ) );
    }

    public void addMouseMotionListener( MouseMotionListener l ) {
        super.addMouseMotionListener( l );
        if ( getInteractiveComponent()!=null )
            getInteractiveComponent().addMouseMotionListener(
                          new MouseMotionEventForwardAdapter( this, l ) );
    }

    public boolean isRequestFocusEnabled() {
        return super.isRequestFocusEnabled() || isDesignMode();
    }
    
    // ---- Skript-Erzeugung ----
    
    public String getSetupScript( WidgetModel wm ) {
        String s = super.getScript( wm );
        if ( wm!=null && wm.getString( WidgetModel.ATTR_ONCHANGE_SCRIPT, null )!=null ) {
            s = addOnChangeCode( wm, s );
        }
        return s;
    }
    
    public void getSubScript( WidgetModel wm, IndentedTextWriter writer )  {
        super.getSubScript( wm, writer );
        if ( wm!=null && wm.getString( WidgetModel.ATTR_ONCHANGE_SCRIPT, null )!=null ) {
            addOnChangeHandlerCode( writer, wm );
        }
    }

    protected String addOnChangeCode( WidgetModel wm, String script ) {
        script = (script==null)?"":script+"\n";
        script += wm.getDisplayName()+"Value := <"+wm.getDisplayName()+">.getValue();\n";
        return script+"<"+wm.getDisplayName()+">.onChange( onChange_"+wm.getDisplayName()+"() );";
    }

    protected void addOnChangeHandlerCode( IndentedTextWriter writer, WidgetModel wm ) {
        writer.newLine();
        writer.add( "sub onChange_"+wm.getDisplayName()+"()" );
        writer.add( "begin" );
        writer.indent();
        writer.add( "if <"+wm.getDisplayName()+">.getValue()="+wm.getDisplayName()+"Value then" );
        writer.indent();
        writer.add( "return;" );
        writer.outdent();
        writer.add( wm.getDisplayName()+"Value := <"+wm.getDisplayName()+">.getValue();" );
        writer.add( wm.getString( WidgetModel.ATTR_ONCHANGE_SCRIPT ) );
        writer.outdent();
        writer.add( "end" );
    }
}
