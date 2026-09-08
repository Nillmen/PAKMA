//
//  ButtonGroupSheet.java
//  jpakma
//
//  Created by Stefan Sch�nberger on Thu Jul 15 2004.
//  Copyright (c) 2004 Stefan Sch�nberger. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.gui.dlg;

import java.awt.*;
import java.awt.event.*;
import java.util.*;
import java.io.*;
import javax.swing.*;
import javax.swing.event.*;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;


public class ButtonGroupSheet extends PropertyDialogSheet implements ListSelectionListener {
    private final static boolean DEBUG = false;
    private Model model = null;
	private DefaultListModel list = new DefaultListModel();
	private JList theList = new JList( list );
    private JTextArea theEditor = new JTextArea();
    private int editIdx = -1;
    private ColorPane cpColor;
    private JTextField tfColorR = new JTextField();
    private JTextField tfColorG = new JTextField();
    private JTextField tfColorB = new JTextField();
    
	private JButton bCreate = new JButton( LT( "Create item" ) );
	private JButton bRemove = new JButton( LT( "Remove item" ) );
	private JButton bUp = new JButton( LT( "Up" ) );
	private JButton bDown = new JButton( LT( "Down" ) );
    
	public ButtonGroupSheet( PropertyDialog owner, String title ) {
		super( owner, LT( "Properties" ) );
		setLayout( new TableLayout( "f", 10 ) );
        
		JPanel pDialog = new JPanel();
		JPanel links = new JPanel();
		JPanel rechts = new JPanel();
		pDialog.setLayout( new TableLayout( "f", 10 ) );
		links.setLayout( new TableLayout( "f", 10 ) );
		rechts.setLayout( new TableLayout( "f", 0 ) );
        
		links.add( new JScrollPane( theList, 
                                    JScrollPane.VERTICAL_SCROLLBAR_AS_NEEDED,
                                    JScrollPane.HORIZONTAL_SCROLLBAR_AS_NEEDED ) );
		rechts.add( bCreate );
		rechts.add( bRemove );
		JPanel tmp = new JPanel();
		tmp.setLayout( new TableLayout( "cc", 0 ) );
		tmp.add( bUp );
		tmp.add( bDown );
		rechts.add( tmp );
        JPanel oben = new JPanel( new TableLayout( "fc", 10 ) );
		oben.add( links );
		oben.add( rechts );
        pDialog.add( oben );
        
        JPanel unten = new JPanel( new TableLayout( "fc", 10 ) );
        JPanel editor = createSubPanel( Application.LT( "Text" ) );
        editor.setLayout( new TableLayout( "f" ) );
        JScrollPane editorScrollPane = new JScrollPane( theEditor, 
                                                        JScrollPane.VERTICAL_SCROLLBAR_AS_NEEDED,
                                                        JScrollPane.HORIZONTAL_SCROLLBAR_AS_NEEDED );
        editorScrollPane.setPreferredSize( new Dimension( 240, 150 ) );
        editor.add( editorScrollPane );
        unten.add( editor );
        
        pDialog.add( cpColor = new ColorPane( "Text color",
                                               tfColorR, tfColorG, tfColorB, null,
                                               Color.black ) );
        unten.add( cpColor );
        pDialog.add( unten );
        
		add( pDialog );
		wireActionListeners();		
    }
    
	public void saveProperties( Model model ) {
		int i = 0;
        if ( editIdx>=0 )
            saveItem( editIdx );
        if ( model==null )
            return;
		model.beginTransaction();
		while ( i<list.size() ) {
			ButtonItem b = (ButtonItem)list.elementAt( i );
            if ( DEBUG )
                System.out.println( "Put button "+i+": "+b );
			model.setString( ButtonGroupWidget.ATTR_BUTTON+i, b.text );
            model.setColor( WidgetModel.ATTR_COLOR+i, b.color );
            ++i;
		}
        model.remove( ButtonGroupWidget.ATTR_BUTTON+i );
        model.remove( WidgetModel.ATTR_COLOR+i );
		model.endTransaction();
	}
    
	public void loadProperties( Model model ) {
        int i = 0;

        this.model = model;

		while ( true ) {
			String text = model.getString( ButtonGroupWidget.ATTR_BUTTON+i, null );
			if ( text==null )
				break;
            Color c = model.getColor( WidgetModel.ATTR_COLOR+i, Color.black );
			list.addElement( new ButtonItem( text, c ) );
            ++i;
		}
	}
	
	private void wireActionListeners() {
        theList.addListSelectionListener( this );

		bCreate.addActionListener( new ActionListener() {
			public void actionPerformed( ActionEvent e ) {
				Widget p = WidgetFactory.getPrototype( (WidgetModel)(getOwner().getModel()) );
				if ( p==null || !(p instanceof ButtonGroupWidget) )
					return;
                if ( editIdx>=0 ) {
                    saveItem( editIdx );
                    editIdx = -1;
                }
				int i = list.size()+1;
				String s = ((ButtonGroupWidget)p).createSampleLabel( i );
				list.addElement( new ButtonItem( s, Color.black ) );
            }});
		
		bRemove.addActionListener( new ActionListener() {
			public void actionPerformed( ActionEvent e ) {
                int idx = theList.getSelectedIndex();
				if ( idx<0 )
					return;
				list.remove( idx );
                editIdx = -1;
            }});

		bUp.addActionListener( new ActionListener() {
			public void actionPerformed( ActionEvent e ) {
                int i = theList.getSelectedIndex();
                if ( i<1 )
                    return;
                if ( editIdx>=0 ) {
                    saveItem( editIdx );
                    editIdx = -1;
                }
                Object o = list.remove( i );
                list.add( i-1, o );
                theList.setSelectedIndex( i-1 );
            }});
        
		bDown.addActionListener( new ActionListener() {
			public void actionPerformed( ActionEvent e ) {
                int i = theList.getSelectedIndex();
                if ( i<0 || i>=list.size()-1  )
                    return;
                if ( editIdx>=0 ) {
                    saveItem( editIdx );
                    editIdx = -1;
                }
                Object o = list.remove( i );
                list.add( i+1, o );
                theList.setSelectedIndex( i+1 );
            }});
	}
    
    protected void saveItem( int idx ) {
        if ( idx>=0 && idx<list.size() ) {
            ButtonItem b = (ButtonItem)list.get( idx );
            b.text = theEditor.getText();
            b.color = cpColor.getColor();
            list.set( idx, b );
        }
    }

    public void valueChanged( ListSelectionEvent e ) {
        if ( e.getValueIsAdjusting() )
            return;
        if ( editIdx>=0 ) {
            saveItem( editIdx );
            editIdx = -1;
        }
        int idx = theList.getSelectedIndex();
        String txt;
        Color c;
        if ( idx<0 || theList.getSelectedIndices().length>1 ) {
            // Mehrfachauswahl oder keine Auswahl
            txt = "";
            c = Color.black;
            editIdx = -1;
        } else {
            ButtonItem b = (ButtonItem)list.elementAt( idx );
            txt = b.text;
            c = b.color!=null?b.color:Color.black;
            editIdx = idx;
        }
        theEditor.setText( txt );
        cpColor.setColor( c );
    }

    protected static class ButtonItem {
        public String text;
        public Color color;
        
        public ButtonItem() {
            this( null, null );
        }

        public ButtonItem( String t, Color c ) {
            text = t;
            color = c;
        }

        public String toString() {
            return text;
        }
    }
}
