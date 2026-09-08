package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.*;
import java.awt.event.*;
import java.util.*;
import java.io.*;
import javax.swing.*;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;

abstract public class ButtonGroupWidget extends InteractiveWidgetBase implements ActionListener {
    private final static Dimension PREF_SIZE = new Dimension( 150, 100 );
	public final static String ATTR_BUTTON = "button";
	public final static String GROUP_BUTTONS = "buttons";
	public final static String PROP_INDEX = "index";
	protected Vector buttons;
	protected ButtonGroup group;
	protected JPanel panel;

	public ButtonGroupWidget() {
		super();
		buttons = new Vector();
		group = new ButtonGroup();
		add( panel = new JPanel() );
	}

	public ButtonGroupWidget( WidgetModel model ) {
		super( model );
	}

    public Dimension getPreferredSize( int size ) {
        return PREF_SIZE;
    }

	public PropertyDialog createPropertyDialog() {
		Model model = getModel();
		PropertyDialog pd = super.createPropertyDialog();
		if ( pd==null )
			pd = new PropertyDialog( model );
		PropertyDialogSheet s = new ButtonGroupSheet( pd, model.getName() );
		pd.addSheet( s, PropertyDialog.FRONT );
		return pd;
	}

	public Color getPreferredColor() {
		return LIGHT_GRAY;
	}

	public synchronized void updateButtons() {
		buttons = new Vector();
		remove( panel );
		group = createGroup();
		add( setInteractiveComponent( panel = new JPanel() ) );
		panel.setLayout( new BoxLayout( panel, BoxLayout.Y_AXIS ) );
		panel.setBorder( BorderFactory.createEmptyBorder( 10, 10, 10, 10 ) );
        Model m = getModel();
		for ( int i=0; ; i++ ) {
			String attr = ATTR_BUTTON+i;
			String text = m.getString( attr, null );
			if ( text==null )
				break;
			AbstractButton btn = createButton( makeHTML( text ) );
            Color c = m.getColor( WidgetModel.ATTR_COLOR+i, null );
            if ( c!=null )
                btn.setForeground( c );
			btn.putClientProperty( PROP_INDEX, new Integer( i+1 ) );
			btn.addActionListener( this );
			if ( group!=null )
				group.add( btn );
			panel.add( btn );
			buttons.add( btn );
		}
	}

	public void initializeModel( WidgetModel wm, Point pos, Dimension size ) {
		super.initializeModel( wm, pos, size );
		if ( !wm.contains( ATTR_BUTTON+0 ) ) {
			for ( int i=0; i<3; i++ )
				putButton( wm, i, createSampleLabel( i+1 ) );
		}
	}

	public void setBackground( Color c ) {
		super.setBackground( c );
		if ( panel!=null ) {
			panel.setBackground( c );
			for ( int i=0; i<buttons.size(); i++ )
				((JComponent)buttons.get( i )).setBackground( c );
		}
	}

	protected void setup() {
		super.setup();
		updateButtons();
	}

	protected void update( Observable o ) {
		super.update( o );
		if ( getModel().hasGroupChanged( GROUP_BUTTONS ) ) {
			updateButtons();
		} else {
			setBackground( getColor() );
			int value = getModel().getInt( ATTR_VALUE );
			selectButtons( value );
		}
	}

	public void actionPerformed( ActionEvent e ) {
		if ( e.getSource() instanceof AbstractButton ) {
			AbstractButton b = (AbstractButton)e.getSource();
			Object o = b.getClientProperty( PROP_INDEX );
			if ( o!=null && (o instanceof Integer) )
				processButtonAction( ((Integer)o).intValue(), b.isSelected() );
		}
	}

	protected static void putButton( WidgetModel wm, int id, String label ) {
        putButton( wm, id, label, null );
	}

    protected static void putButton( WidgetModel wm, int id, String label, Color c ) {
		String keyLabel = ATTR_BUTTON+id;
        String keyColor = WidgetModel.ATTR_COLOR+id;
		if ( label!=null ) {
			wm.beginTransaction();
			wm.setString( keyLabel, label );
			wm.assignGroup( keyLabel, GROUP_BUTTONS );
			wm.setColor( keyColor, c==null?Color.black:c );
			wm.assignGroup( keyColor, GROUP_BUTTONS );
			wm.endTransaction();
		} else {
			wm.remove( keyLabel );
			wm.remove( keyColor );
        }
	}

	public static String getButton( WidgetModel wm, int id ) {
		return wm.getString( ATTR_BUTTON+id, null );
	}
		
	protected AbstractButton getButton( int id ) {
		if ( id>0 && id<=buttons.size() )
			return (AbstractButton)buttons.get( id-1 );
		else
			return null;
	}

	protected int getButtonCount() {
		return buttons.size();
	}

	protected ButtonGroup createGroup() {
		return new ButtonGroup();
	}

	public String createSampleLabel( int id ) {
		return Application.LT( "Button" )+" "+id;
	}

    protected String makeHTML( String text ) {
        StringWriter s = new StringWriter();
        s.write( "<html>" );

        if ( text!=null ) {
            int i = 0, j;
            while ( (j = text.indexOf( "\n", i ))>=0 ) {
                s.write( text.substring( i, j ) );
                i = j+1;
                if ( i>=text.length() )
                    return s.toString();
                s.write( "<br>" );
            }
            s.write( text.substring( i ) );
        }
        return s.toString();
    }

	abstract protected void selectButtons( int value );
	abstract protected void processButtonAction( int id, boolean selected );
	abstract protected AbstractButton createButton( String label );
}
