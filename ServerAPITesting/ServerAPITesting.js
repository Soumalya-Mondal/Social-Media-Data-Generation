import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
    duration : '1m',
    vus : 1,
    thresholds : {
        http_req_duration : ['p(95)<500'],
        http_req_failed : ['rate<0.1']
    }
};

const baseUrl = 'http://127.0.0.1:5000';

const userIds = [
    'nbEhoAD9xrGwbkRO',
    '6MDcg15pYw8FdPhe',
    '2obWYkUB3YqVY2kU',
    'vjnnNUEbsnRNrSyX',
    'Jt3OZVH3Z2UnqW0L',
    'IXRcSaHjxpzbOC2g',
    'GfhCaomRQsDH3Mic',
    'BXiJdedWONk4YjoU',
    '6A1AM99rxiqgd0T4',
    'r5PixIpEcjFuAjan'
];

const postIds = [
    'lqCLRYAvw0Yh2e4I',
    'uCm5iBYTalSWr0Z0',
    'Z5TLO9P7VAcLIcR4',
    '5g7VAyaE5b0hhbMG',
    'bvLIFqhere81Y8QF',
    'RXhBeGFruVvhdYLm',
    '1izwSkVc9Zb5XRED',
    '1aAoluN2763ygVYQ',
    '5vXYwy2intHTM18X',
    'Du2Hbkra3Fbsar75'
];

const profileEndpoints = userIds.map((userId) => ({
    name : `Profile - ${userId}`,
    url : `${baseUrl}/api/profile?userid=${encodeURIComponent(userId)}`
}));

const fullProfileEndpoints = userIds.map((userId) => ({
    name : `FullUserProfile - ${userId}`,
    url : `${baseUrl}/api/fulluserprofile?userid=${encodeURIComponent(userId)}`
}));

const userPostsEndpoints = userIds.map((userId) => ({
    name : `UserPosts - ${userId}`,
    url : `${baseUrl}/api/userposts?userid=${encodeURIComponent(userId)}`
}));

const postEndpoints = postIds.map((postId) => ({
    name : `Post - ${postId}`,
    url : `${baseUrl}/api/post?postid=${encodeURIComponent(postId)}`
}));

const endpoints = [
    { name : 'Home', url : `${baseUrl}/` },
    { name : 'Health', url : `${baseUrl}/health` },
    { name : 'Dashboard', url : `${baseUrl}/dashboard` },
    { name : 'DatabaseDetails', url : `${baseUrl}/databasedetails` },
    ...profileEndpoints,
    ...fullProfileEndpoints,
    ...userPostsEndpoints,
    ...postEndpoints
];

export default function () {
    endpoints.forEach((endpoint) => {
        const response = http.get(endpoint.url, { tags : { name : endpoint.name } });

        check(response, {
            [`${endpoint.name}: status is 200, 400, or 500`] : (responseObject) =>
                responseObject.status === 200 || responseObject.status === 400 || responseObject.status === 500,
            [`${endpoint.name}: response time is below 500ms`] : (responseObject) => responseObject.timings.duration < 500
        });
    });

    sleep(1);
}
