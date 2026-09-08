//
//  SimpleBinEncoder.java
//  jpakma
//
//  Created by Stefan Schoenberger on Thu Oct 23 2003.
//  Copyright (c) 2003 Stefan Schoenberger. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.util.convert;

import java.io.*;
import java.util.*;
import java.net.*;

public class SimpleBinEncoder {
    protected byte[] getBytesFromFile( File file ) throws IOException {
        InputStream is = new FileInputStream( file );
        long length = file.length();

        if ( length>Integer.MAX_VALUE )
            return null;

        byte[] bytes = new byte[ (int)length ];

        int offset = 0;
        int numRead = 0;
        while ( offset<bytes.length
                && (numRead=is.read( bytes, offset, bytes.length-offset ) )>=0 ) {
            offset += numRead;
        }

        if ( offset<bytes.length ) {
            throw new IOException( "Could not completely read file "
                                   +file.getName() );
        }

        is.close();
        return bytes;
    }

    private static class ByteBucket {
        byte[] data;
        int len;

        public ByteBucket( byte[] data, int len ) {
            this.data = data;
            this.len = len;
        }

        public byte[] getData() {
            return data;
        }

        public int getLength() {
            return len;
        }
    }
    
    protected byte[] getBytesFromURL( URL url ) {
        if ( url==null )
            return null;
        
        long len = 0;
        byte[] bytes = null;
        LinkedList blocks = new LinkedList();

        try {
            InputStream is = url.openStream();
            byte[] buf = new byte[1024];
            int l;
            while ( (l=is.read( buf ))>0 ) {
                blocks.add( new ByteBucket( buf, l ) );
                buf = new byte[1024];
                len += l;
                if ( len>Integer.MAX_VALUE )
                    return null;
            }

            bytes = new byte[ (int)len ];
            Iterator i = blocks.iterator();
            l = 0;
            while ( i.hasNext() ) {
                ByteBucket b = (ByteBucket)i.next();
                byte[] d = b.data;
                for ( int j=0; j<b.len; )
                    bytes[l++] = d[j++];
            }                
        } catch ( Exception e ) {
            return null;
        }

        return bytes;
    }

    public String encode( URL url ) {
        try {
            byte[] data = getBytesFromURL( url );
            return encode( data );
        } catch ( Exception e ) {
            return null;
        }
    }

    public String encode( File file ) {
        try {
            byte[] data = getBytesFromFile( file );
            return encode( data );
        } catch ( Exception e ) {
            return null;
        }
    }

    public String encode( byte[] data ) {
        int i, j = 0, blen = data.length;
        int len = blen*2;
        byte[] s = new byte[len];
        for ( i=0; i<blen; i++ ) {
            byte b = data[i];
            byte b1 = (byte)((b>>4)&0x0F);
            byte b2 = (byte)(b&0x0F);
            b1 = (byte)(b1>=0x0A?b1-0x0A+'A':b1+'0');
            b2 = (byte)(b2>=0x0A?b2-0x0A+'A':b2+'0');
            s[j++] = b1;
            s[j++] = b2;
        }
        return new String( s );
    }
}
