//
//  PMMeasurementSource.java
//  jpakma
//
//  Created by Stefan Sch�nberger on Wed Jan 14 2004.
//  Copyright (c) 2004 Stefan Sch�nberger. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.gui.dlg;

import java.awt.event.*;
import java.util.*;
import javax.swing.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.util.LocalizedStrings;
import de.uniwuerzburg.physik.pakma.gui.Application;
import de.uniwuerzburg.physik.pakma.gui.util.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.measle.*;

public class PMMeasurementSource extends PropertySubPanel {
    protected Document doc = null;
    protected JRadioButton rbGUI, rbChannel;
    protected JComboBox cbGUI, cbChannel;
    protected ButtonGroup bgroup = new ButtonGroup();
    protected JComponent standardInput = null;
    
    public PMMeasurementSource( Document doc ) {
        this( doc, null );
    }
    
    public PMMeasurementSource( Document doc, String title ) {
        super( title );
        this.doc = doc;
        
        setLayout( new TableLayout( "lf", 15 ) );
        
        add( rbGUI = new JRadioButton() );
        bgroup.add( rbGUI );
        add( new JLabel( LocalizedStrings.get( "Scrollbar/Button" ) ) );
        add( new JLabel() );      
        add( cbGUI = new JComboBox( getGUISources( doc ) ) );
        cbGUI.addActionListener( new SelectAction( rbGUI ) );
        
        add( rbChannel = new JRadioButton() );
        bgroup.add( rbChannel );
        add( new JLabel( LocalizedStrings.get( "Channel" ) ) );
        add( new JLabel() );
        add( cbChannel = new JComboBox( getMeasleChannels() ) );
        cbChannel.addActionListener( new SelectAction( rbChannel ) );
    }

    public JComponent getStandardInputTarget() {
        return standardInput==null?cbGUI:standardInput;
    }

    public void loadProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;

        String value = wm.getString( PMWidget.ATTR_GUI_ELEMENT, null );
        cbGUI.setSelectedItem( value );
        value = wm.getString( PMWidget.ATTR_MEASURE_CHANNEL, null );
        setIndex( cbChannel, value );

        int mt = wm.getInt( PMWidget.ATTR_MEASURE_TYPE, 6 );
        if ( mt==6 ) {
            rbGUI.setSelected( true );
            standardInput = cbGUI;
        } else {
            rbChannel.setSelected( true );
            standardInput = cbChannel;
        }
    }

    public void saveProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;
        wm.beginTransaction();
        try {
            wm.setInt( PMWidget.ATTR_MEASURE_TYPE, rbGUI.isSelected()?6:9 );
            wm.setString( PMWidget.ATTR_GUI_ELEMENT,
                          (String)cbGUI.getSelectedItem() );
            ChannelInfo ci = (ChannelInfo)cbChannel.getSelectedItem();
            if ( ci!=null )
                wm.setString( PMWidget.ATTR_MEASURE_CHANNEL, ci.getID() );
        } finally {
            wm.endTransaction();
        }
    }
    
    private void setIndex( JComboBox cb, String text ) {
        for ( int i=0; i<cb.getItemCount(); i++ ) {
            Object o = cb.getItemAt( i );
            if ( o instanceof ChannelInfo ) {
                String id = ((ChannelInfo)o).getID();
                if ( id.equals( text ) ) {
                    cb.setSelectedIndex( i );
                    break;
                }
            }
        }
    }

    private Vector getMeasleChannels() {
        BufferedMeasleManager mm = Application.getMeasleManager();
        Vector v = mm.getAllChannelNames();
        Vector result = new Vector( v.size() );
        for ( int i=0; i<v.size(); i++ ) {
            result.add( new ChannelInfo( mm, v.get( i ).toString() ) );
        }
        return result;
    }
    
    private Vector getGUISources( Document doc ) {
        if ( doc==null )
            return null;

        Vector v = new Vector ();
        Iterator i = doc.getIterator();
        while ( i.hasNext() ) {
            Object key = i.next();
            Model m = doc.get( key );
            if ( !(m instanceof WidgetModel) )
                continue;
            WidgetModel wm = (WidgetModel)m;
            Widget proto = WidgetFactory.getPrototype( wm.getClassName() );
            String name = wm.getName();
            if  ( proto instanceof ScrollbarWidget 
                  || proto instanceof ButtonWidget 
                  || proto instanceof ChoiceWidget 
                  || proto instanceof OptionWidget )
                v.addElement( name );
            else if ( proto instanceof TouchpadWidget
                      || proto instanceof MouseMeasureWidget ) {
                // v.addElement( name );
                v.addElement( name+" (0)" );
                v.addElement( name+" (1)" );
            }
        }
        Collections.sort( v );
        return v;
    }
    
    private class SelectAction implements ActionListener {
        private JRadioButton rb;
        
        public SelectAction( JRadioButton radioButton ) {
            rb = radioButton;
        }

        public void actionPerformed( ActionEvent e ) {
            rb.setSelected( true );
        }
    }

    private class ChannelInfo {
        private String id;
        private MeasleManagerInterface mm;

        public ChannelInfo( MeasleManagerInterface mm, String channelID ) {
            this.id = channelID;
            this.mm = mm;
        }
        
        public String getID() {
            return id;
        }

        public String toString() {
            return id+" ()";
        }
    }
}
