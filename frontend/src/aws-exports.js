import { Amplify } from 'aws-amplify';

Amplify.configure({
  Auth: {
    Cognito: {
      userPoolId: 'us-east-1_nV4bC7usn',
      userPoolClientId: '7ravk4igkklq1r22sv7nui6v83',
      identityPoolId: 'us-east-1:8612c842-61e4-4d97-8158-413c30e4537c',
    }
  }
});

export const API_ENDPOINT = "https://amva16kf3a.execute-api.us-east-1.amazonaws.com/prod";
