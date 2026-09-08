//
//  Answer.java
//  jpakma
//
//  Created by Stefan Schoenberger on Mon Feb 24 2003.
//  Copyright (c) 2003 Uni Wuerzburg. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.measle.dev;


public class Answer {
    public String data;
    public long timestamp;

    public Answer( String data, long timestamp ) {
        this.data = data;
        this.timestamp = timestamp;
    }

    public Answer( String data ) {
        this( data, System.currentTimeMillis() );
    }

    public String getData() {
        return data;
    }

    public long getTimestamp() {
        return timestamp;
    }

    public String toString() {
        return timestamp+": "+data;
    }
}
